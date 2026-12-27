"""What's in each room of Starfall Castle: its floor (rooms_starfall.py), its furniture, the clutter of people living there, and its magic.
A Room is a bay's own frame with a floor under it: whatever is put down stands on whatever height the floor has there."""
import math

import numpy as np

import lay_starfall as ls
from floors import inside
from props_starfall import H, HALL, half, pt
from rooms_starfall import FLOORS, W


class Room:
    def __init__(self, L, i, name, walls=None, floor=None, up=False, **tiles):
        """i: the bay. walls: which Walls (0 beams, 1 vault, 2 coffers, 3 dome, 4 galleried, 5 two storeys). floor: a name in FLOORS."""
        self.L, self.i, self.base = L, i, HALL + (H if up else 0); self.F = FLOORS[floor or name]; L.group = name; self.name = name; self.w = W; self.lift = 0.0
        own = name + str(i) if name == 'Suites' else name; tiles = {k: ('Beams' + own if v == 'Beams' and own in ls.WOODS else 'Planks' + own if v == 'Planks' and own in ls.DECKS else v) for k, v in tiles.items()}
        with self.here():
            if walls is not None:
                L.put('Starfall/Walls%d' % walls, (0, 0, 0), solid=True, **tiles)
            L.put('Starfall/Floor' + (floor or name), (0, .022, 0), solid=True, **tiles); [L.box(p, z, turn=t, name='StairWalk') for p, z, t in self.F.boxes()]

    def here(self):
        return ls.bay(self.L, self.i, self.base)

    def y(self, x, z, up=None):
        """The floor's height; up: stand on this height instead (a loft's)."""
        return up if up is not None else self.F.y(x, z)

    def p(self, x, z, dy=0.0, up=None):
        return np.array([x, self.y(x, z, up) + dy, z])

    def put(self, model, x, z, yaw=0, dy=0.0, up=None, scale=1.0, sit=None, off=0.0, **k):
        """sit: how high its seat is, if it has one."""
        with self.here():
            self.L.put(model if '/' in model else 'Starfall/' + model, self.p(x, z, dy, up), yaw, scale, **k)
            if sit is not None:
                with self.L.at(self.p(x, z, 0, up), yaw):
                    [self.L.mark('seat', (q, 0, off), 0, h=sit) for q in (SITS.get(model, (0,)))]

    def float(self, model, x, y, z, yaw=0, name='Drift', scale=1.0, **k):
        """Something the magic holds up, y over the room's ground."""
        with self.here():
            self.L.put(model if '/' in model else 'Starfall/' + model, (x, y, z), yaw, scale, loose=True, name=name, **k)

    def wallside(self, model, q, z, dy=0.0, up=0.0, off=.34, scale=1.0, **k):
        """On or against a side wall (q -1 left, 1 right), facing into the room."""
        with self.here():
            self.L.put(model if '/' in model else 'Starfall/' + model, (q * (half(z) - off), up + dy, z), -q * 90, scale, **k)

    def mark(self, kind, x, z, yaw=0, dy=0.0, up=None, **k):
        with self.here():
            self.L.mark(kind, self.p(x, z, dy, up), yaw, **k)

    def lamp(self, x, y, z, colour='#ffd0a0', reach=13, strength=1.2):
        with self.here():
            self.L.lamp((x, y, z), colour, reach, strength)


SITS = {'TheatreSeat': (-.42, .42), 'Room/Couch': (-.5, .5), 'Room/SeatBench': (-.6, 0, .6), 'Bench2': (-1, 0, 1)}


def theatre(L):
    """The Lantern Theatre. The rows climb, the balcony is behind them all, and nothing at all stands, hangs or drifts between a seat and the screen (sightlines.py checks it)."""
    R = Room(L, 3, 'Theatre', 5, Floor='Velvet', Floor2='Parquet', Side='Velvet', Step='Velvet', Cloth='Velvet', Paper='Damask', Ceil='Stars', Trim='Gold', Wood='Beams')
    R.put('Proscenium', 0, 0, up=0, Cloth='#b02040', Glow='#ffd070*1', Crystal='#8fd0ff*0.6')
    with R.here():
        L.mark('video', (0, 7.2, 25.05), 180, name='Theatre', w=13.7, h=7.8)
    R.mark('videopanel', 3.4, 1.5, 0, 1.4); R.mark('lampswitch', -3.4, 1.2, 0, 1.4, group='Theatre')
    for z, c in ((9.9, '#b02040'), (12.7, '#8a2a80'), (15.5, '#b02040')):
        for q in (-1, 1):
            for x in (2.35, 4.6, 6.85, 9.1):
                R.put('TheatreSeat', q * x, z + .012 * x * x, -q * x * 1.5, sit=.58, Paint=c, solid=.9)
    for k, x in enumerate((-7.4, -4.6, -1.9, 1.9, 4.6, 7.4)):                                        # down in front: cushions to lie back on
        R.put('FloorCushion%d' % (k % 2), x, 18.7 + .02 * x * x, x * -2, scale=1.35, Paint=('#ff9ac8', '#8fd0ff', '#ffd070')[k % 3], Cloth='#ffe8c8'); R.mark('seat', x, 18.6 + .02 * x * x, -x * 2, h=.26)
    for up, z, c in ((7.5, 5.35, '#8a2a80'), (8.55, 2.75, '#b02040')):                                # the balcony
        for q in (-1, 1):
            for x in ((2.9, 5.2, 7.5, 9.8) if z < 5 else (1.5, 3.8, 6.1, 8.4)):
                R.put('TheatreSeat', q * x, z - .010 * x * x * (z > 5), -q * x * 1.2, up=up, sit=.58, Paint=c, solid=.9)
    R.put('MagicLantern', -4.0, 1.5, 0, up=8.55, solid=.8, Glow='#fff0b0*1')
    # under the balcony: tickets, sweets, somewhere to wait
    R.put('SnackCart', -9.0, 1.9, 8, scale=1.15, Paint='#c8303a', Glass='#ffe8b0*0.6', solid=.9); R.put('Sight/TicketBooth', 9.3, 2.1, -6, scale=.85, solid=.9, Paint='#8a2050', Neon='#ffd070*0.9', Glow='#ffd070*0.9')
    [R.put('Stanchion', q * 4.9, 5.3 - .9 * j, 90, Cloth='#b02040') for q in (-1, 1) for j in (0, 1)]; [R.put('Room/SeatBench', q * 5.4, 7.9, 180, sit=.48, Paint='#8a2050') for q in (-1, 1)]; [R.put('Green/PotTopiary%d' % (q > 0), q * 2.3, 1.9, scale=1.4, Leaf='#58a84c', Pot='#ffd070') for q in (-1, 1)]
    [R.wallside('Poster%d' % k, q, z, 2.5, Glow='#ffe080*1') for k, (q, z) in enumerate(((-1, 7.2), (1, 7.2), (-1, 11.4), (1, 11.4)))]; [R.wallside('Poster%d' % k, q, z, 2.5, Glow='#ffe080*1') for k, (q, z) in enumerate(((1, 15.5), (-1, 15.5), (1, 19.7), (-1, 19.7)))]
    [R.wallside('Room/Sconce', q, z, 3.3, .75 - .1, scale=1.5, Crystal='#ffd890*1') for q in (-1, 1) for z in (9.27, 13.45, 17.63)]; [R.wallside('Starfall/Curtain2', q, z, 13.6, off=.5, scale=(1.5, 1.9, 1), Cloth='#8a2050') for q in (-1, 1) for z in (9.4, 13.6, 17.8)]
    R.lamp(0, 4.4, 3.4, '#ffc080', 11, 1.3); [R.lamp(q * 11, 3.4, z, '#ff9a80', 9, .9) for q in (-1, 1) for z in (11, 18)]; R.lamp(0, 11.6, 5, '#c890ff', 14, .9); R.lamp(0, 2.2, 21.5, '#ffb080', 9, .8)
    # the magic: popcorn that finds you, lights that keep to the walls, a sky for a ceiling
    [R.float('PopTub', q * x, y, z, k * 50, scale=1.3, Paint='#d8304a') for k, (q, x, y, z) in enumerate(((-1, 8.2, 2.9, 1.7), (-1, 9.9, 3.3, 1.6), (-1, 10.8, 2.6, 2.0), (1, 7.0, 3.4, 1.5), (1, 11.2, 3.0, 1.6)))]


# ------------------------------------------------------------------ hands for filling a room
GAPS = (2.99, 7.17, 11.36, 15.54, 19.72, 23.9)          # the middles of the bare walls between the pillars
TOPS = (7.1, 7.1, 7.1, 5.85, 14.7, 14.7, 7.1, 7.1, 7.1, 7.1, 7.1, 5.5, 7.1)


def _sides(R, left, right, glow='#ffd070*0.7', paint='#8a5cf0', pot='#d88a5c'):
    """What stands along the side walls, a word for each gap between pillars, things in one gap joined by +:
    B0 B1 bookshelves, K0 K1 big bookcases, P potions, N a nook to sit in, S curtains, T a clock, w0-w9 something on the wall, q a portrait, r a star chart,
    and at its foot h0-h9 a heap, t a trunk, d a desk and chair, b a bench, l a lamp, p0 p1 a tall plant, m an armchair and its table, f a fern, c a coat stand, _ nothing."""
    n = 0
    for q, spec in ((-1, left), (1, right)):
        for k, cell in enumerate(spec.split()):
            z = GAPS[k]; low = [c for c in cell.split('+') if c[0] in 'htdblpmfc']; g = dict(Glow=glow)
            for c in cell.split('+'):
                if c == '_':
                    continue
                n += 1; h = lambda off: R.y(q * (half(z) - off), z)
                if c[0] == 'B':
                    R.wallside('Room/BookShelf' + c[1], q, z, up=h(.6), scale=1.05, solid=.95, **g)
                elif c[0] == 'K':
                    R.wallside('Room/BookcaseBig' + c[1], q, z, up=h(.6), scale=.64, solid=.95, **g)
                elif c == 'P':
                    R.wallside('Room/PotionCabinet', q, z, up=h(.6), scale=1.05, solid=.95, **g)
                elif c == 'N':
                    R.wallside('Nook', q, z, up=h(1.0), solid=True, Paint=paint, Cloth=paint, Paper='Stars', **g)
                    with R.here():
                        [R.L.mark('seat', (q * (half(z) - 1.1), h(1.0), z + dz), -q * 90, h=.62) for dz in (-.6, .6)]
                elif c == 'S':
                    R.wallside('Swag', q, z, up=h(.6), Cloth=paint)
                elif c == 'T':
                    R.wallside('Room/TallClock', q, z, up=h(.6), scale=1.05, solid=.9)
                elif c[0] == 'w':
                    R.wallside('WallBit' + c[1], q, z, 2.35 if low else 2.0, h(.6), scale=1.15, Crystal='#8fe0ff*0.6', Paint=paint, **g)
                elif c in 'qr':
                    R.wallside('Room/' + ('Portrait' if c == 'q' else 'StarChart'), q, z, 2.7, h(.6), scale=1.15)
                else:
                    j = low.index(c); dz = 0 if len(low) == 1 else (-.95, .95, 0)[j]; x = q * (half(z + dz) - (.95 if c[0] in 'hpf' else .8)); a = -q * 90; zz = z + dz
                    if c[0] == 'h':
                        R.put('Heap' + c[1], x, zz, n * 73, Paint=paint, **g)
                    elif c == 't':
                        R.put('Room/Trunk', x, zz, a + n * 9 % 24 - 12, solid=.9)
                    elif c == 'd':
                        R.put('Room/WritingDesk', q * (half(zz) - .75), zz, a, solid=.9, **g); R.put('Room/SideChair', q * (half(zz) - 1.55), zz + .1, -a + 14, sit=.5, Paint=paint)
                    elif c == 'b':
                        R.put('Room/SeatBench', q * (half(zz) - .62), zz, a, scale=1.3, sit=.62, Paint=paint)
                    elif c == 'l':
                        R.put('LampTall', q * (half(zz) - .75), zz, 0, Cloth='#ffe0b0', **g)
                    elif c[0] == 'p':
                        R.put('PlantTall' + c[1], x, zz, n * 60, solid=.4, Pot=pot, Paint=paint, Leaf='#6fc04a', **g)
                    elif c == 'm':
                        R.put('Room/ArmChair', q * (half(z) - 1.0), z - .5, a + q * 16, sit=.52, Paint=paint); R.put('SideTab', q * (half(z) - .8), z + .55, n * 50, Paint=paint, **g)
                    elif c == 'f':
                        R.put('Room/FernUrn', x, zz, n * 40, scale=.85, Leaf='#5cb85c')
                    elif c == 'c':
                        R.put('Room/CoatStand', x, zz, n * 40, Paint=paint)


def _front(R, model, x, dy=0.0, up=0.0, scale=1.0, **k):
    """On the inside of the front wall."""
    with R.here():
        R.L.put(model if '/' in model else 'Starfall/' + model, (x, up + dy, .93), 0, scale, **k)


def _far(R, model, x, dy=0.0, up=None, scale=1.0, off=0.0, **k):
    """On the far wall."""
    with R.here():
        R.L.put(model if '/' in model else 'Starfall/' + model, (x, (R.y(x, 25.4) if up is None else up) + dy, 25.88 - off), 180, scale, **k)


def _moths(R, n, x=(-9, 9), z=(3, 23), y=(2.6, 4.6), glow='#ffd070*1', seed=0):
    """Candle-moths, about the room at different heights."""
    for k in range(n):
        u, v, w = ((k + seed) * .618) % 1, ((k + seed) * .7549 + .2) % 1, ((k + seed) * .5698 + .4) % 1; R.float('Moth%d' % ((k + seed) % 3), x[0] + (x[1] - x[0]) * u, y[0] + (y[1] - y[0]) * w, z[0] + (z[1] - z[0]) * v, k * 97, 'Flutter', 1.15, Glow=glow)


def _sprites(R, s, spots, glow, scale=1.5):
    for k, (x, y, z) in enumerate(spots):
        R.float('Sprite%d' % s, x, y, z, 180 + k * 47 % 90 - 45, 'Flutter', scale, Glow=glow)


def _hang(R, kind, x, z, top, scale=1.2, paint='#e8904c', glow='#ffd070*0.9', name='Sway'):
    R.float('Hang%d' % kind, x, top - .1, z, (x * 37 + z * 11) % 360, name, scale, Paint=paint, Glow=glow, Leaf='#6fc04a')


def _desks(R, spots, c, seed=0):
    for k, (x, z, yaw) in enumerate(spots):
        R.put('Bench2', x, z, yaw, sit=.52, off=-.46, solid=.95, Paint=c)
        if (k + seed) % 2:
            with R.here(), R.L.at(R.p(x, z), yaw):
                R.L.put('Starfall/Litter%d' % ((0, 2, 5, 4, 1, 11)[(k + seed) % 6]), (.95 if k % 4 < 2 else -.95, .82, .18), k * 40, .85, Paint=c, Glow='#ffe080*0.9')


def table(R, x, z, c, k, chairs=3, dy=0.0, up=None, chair='Room/SideChair', model='Room/RoundTable', top=.87, r=1.25, scale=1.1, turn=20):
    """A table with something on it and people's chairs pushed back any old how."""
    R.put(model, x, z, k * 31, dy, up, scale, solid=.8, Paint=c); R.put('Litter%d' % (k % 12), x, z, k * 67, dy + top * scale, up, Paint=c, Glow='#ffd070*0.8')
    for j in range(chairs):
        a = turn + 360 * j / chairs + (k * 7 % 11) - 5; p = pt(r * scale + .06 * ((j + k) % 3), a); R.put(chair, x + p[0], z + p[2], a + 180 + (j * 13 + k * 5) % 17 - 8, dy, up, sit=.5, Paint=c)


for _f in (_sides, _front, _far, _moths, _sprites, _hang, _desks):
    setattr(Room, _f.__name__[1:], _f)


# ------------------------------------------------------------------ the seven schools
HEARTS = {0: 1.08, 1: 1.12, 2: 1.05, 3: .80, 4: 1.12, 5: 1.0, 6: .74}
HGLOW = ('#ffb050*1', '#c8f0ff*0.8', '#ffe860*1', '#ffe0a0*1', '#8fffb0*1', '#ffe0a0*1', '#ffe080*1')


def _class(L, i, s, walls, **tiles):
    """What every classroom has: the thing its school's built round, its professor, their desk, boards that hold themselves up, things for hanging cloaks on."""
    name = list(ls.SCHOOLS)[s]; c = ls.SCHOOLS[name]; R = Room(L, i, 'Class' + name, walls, **tiles); R.c = c; R.top = TOPS[walls]
    R.put('SchoolHeart%d' % s, 0, 24.0, 180, scale=HEARTS[s], solid=.9, Glow=HGLOW[s], Crystal='#9adcff*0.35', Leaf='#5cb85c', Petal='#ff9ac8', Flame='#ffb050*1', Bark='Bark', Stone='Stone')
    R.mark('professor', -3.1, 19.0, 180, school=s); R.put('Room/TeachersDesk', 3.3, 19.4, 180, scale=1.15, solid=.9); R.put('Room/BookPile%d' % (s % 2), 4.7, 19.9, s * 50); R.put('Heap%d' % ((1, 5, 7, 3, 1, 0, 1)[s]), 5.3, 18.9 if s != 5 else 17.9, s * 70, Paint=c, Glow='#ffd070*0.7')
    for q in (-1, 1):
        R.float('Room/ChalkBoard', q * 7.9, 3.5 + (0, 0, .2, .4, -.4, .2, -.2)[s], 23.4, 180 + q * 20, 'Drift', .74)
        for z in (5.08, 9.27, 13.45, 17.63):
            R.wallside('Castle/BannerPicture', q, z, R.top - (1.0 if walls != 1 else 2.6), off=.66, scale=(.72, .72, 1), Cloth='Banner' + name, Gold='Gold')
        R.front('WallBit%d' % (2 if q < 0 else 5), q * 4.35, 2.3, scale=1.05, Paint=c, Glow='#ffd070*0.7'); R.front('WallBit%d' % ((6, 1, 7, 3, 8, 9, 6)[s] if q < 0 else (1, 3, 6, 4, 3, 1, 7)[s]), q * 10.55, 2.6, scale=.95, Paint=c, Glow=c + '*0.8', Crystal='#8fe0ff*0.6')
    R.float('QuillAir', 3.2, R.y(3.2, 19.4) + 1.55, 18.75, 160, 'Write', 1.0, Glow=c + '*1'); R.moths(5, seed=s * 3, glow=HGLOW[s] if s in (1, 4) else '#ffd070*1', y=(3.0, 4.4))
    return R


def fire(L, i):
    R = _class(L, i, 0, 0, Floor='Brick', Floor2='Stone', Ring='Lava', Side='Soot', Step='Brick', Paper='Soot', Ceil='CeilWood', Trim='Stone', Wood='Beams'); c = R.c
    R.desks([(q * x, z, -q * a) for z in (8.7, 12.9) for q in (-1, 1) for x, a in ((3.0, 3), (6.7, 10))] + [(-5.4, 4.2, 6), (5.4, 4.2, -6)], c)
    R.sides('w2+h0+h8 B0 w4+t K0 w8+h9 _', 'w0+b B1 w3+h1 P w5+h7 _', glow=c + '*0.7', paint=c)
    for q in (-1, 1):
        R.put('Grate', q * 9.9, 16.8, 0, dy=0, up=.0, solid=True); R.put('Kiln', q * (half(23.4) - 1.7), 23.4, -q * 110, scale=1.05, solid=.8, Paint='#e8542c', Flame='#ffb050*1'); R.mark('fire', q * (half(23.4) - 2.3), 23.2, 0, .6, size=.5); R.put('Street/CoalHeap%d' % (q > 0), q * (half(20.6) - 1.0), 21.0, 40, scale=.8); R.lamp(q * 9.9, .4, 10.5, '#ff7a30', 9, 1.5); R.lamp(q * 9.9, .4, 19.5, '#ff7a30', 9, 1.5); [R.mark('sparks', q * 9.9, z, 0, r=1.4, colour='#ffa040') for z in (9.5, 20.5)]
    R.put('Bellows', -6.6, 19.4, 40, solid=.8); R.put('Cauldron', 6.9, 19.5, 20, solid=.8, Glow='#ff9a40*1'); R.mark('steam', 6.9, 19.5, 0, 1.2, r=.4); None; R.put('Room/FireIrons', 7.9, 22.2, 200, scale=1.1); R.put('Street/CoalHeap0', -8.2, 21.0, 30, scale=.7)
    R.float('RuneRing0', 0, -1.17, 17.6, 0, 'Spin', 2.1, Glow='#ff8a40*0.8'); R.sprites(0, ((-9.9, .9, 8), (9.9, 1.2, 12.4), (-9.9, .7, 13.4), (9.9, .8, 21), (-4.5, 1.6, 17), (1.6, 2.4, 6), (5.2, 1.0, 21.8)), '#ff9a40*1'); [R.float('CandleRing', x, 5.0, z, x * 30, 'Drift', 1.25, Glow='#ffa040*1') for x, z in ((-4.8, 9), (4.8, 12.4), (0, 17.4))]; [R.hang(k, x, z, 7.1, 1.15) for k, x, z in ((1, -7.6, 5.2), (3, 7.4, 6), (0, 0, 4.4))]; R.lamp(0, 5.2, 8, '#ffb080', 14, 1.1); R.lamp(0, 3.0, 20.6, '#ff9a50', 13, 1.7)


def ice(L, i):
    R = _class(L, i, 1, 1, Floor='Snow', Floor2='IceTile', Side='SnowSide', Step='Snow', Paper='Snow', Ceil='Snow', Trim='Trim', Wood='Beams', Deck='Planks'); c = R.c
    R.desks([(-6.0, 5.0, 14), (-2.5, 4.6, 6), (1.2, 4.6, -4), (4.6, 5.2, -14)] + [(-10.6, 8.6, 62), (-10.9, 12.9, 88), (-10.9, 17.2, 112)], c, 1)
    R.sides('w2+h8 w8 w1 w3 w0 P', 'B0 B1 w5+h3 w6+b w3+h2 P', glow='#a0e0ff*0.8', paint=c)
    R.put('IceSlide', 8.1, 9.0, -50, up=-.9, scale=(1, 1.15, 1), solid=True, Crystal='#8fd8ff*0.25'); R.put('Igloo', 10.0, 6.0, -90, scale=.95, solid=.8, Glow='#ffd890*1', Cloth='#c84a72'); [R.mark('seat', x, z, 270, h=.3) for x, z in ((10.4, 5.5), (10.4, 6.6))]; R.put('SnowFolk0', 5.9, 21.8, 200, scale=1.2, solid=.7); R.put('SnowFolk1', -7.6, 21.6, 150, scale=1.15, solid=.7); R.put('SnackCart', 10.6, 21.2, -120, scale=1.1, Paint='#5a9ad8', Glass='#ffe8b0*0.6', solid=.9); R.mark('mug', 10.0, 20.4, 0, .9)
    for x, z, y in ((10.4, 4.2, 200), (8.6, 4.6, 140)):                         # up in the loft: somewhere warm
        R.put('Room/ArmChair', x, z, y + 180, up=3.7, sit=.52, Paint='#5a9ad8')
    R.put('SideTab', 9.5, 3.7, 0, up=3.7, Paint=c, Glow='#ffd070*0.9'); R.put('Heap2', 11.6, 7.4, 40, up=3.7); R.put('Rug0', 9.8, 5.6, 0, .012, 3.7, 1.0, Paint='#5a9ad8'); R.put('LampTall', 11.9, 3.9, up=3.7, Cloth='#bfe6ff', Glow='#c8f0ff*0.8')
    [R.put('Room/SnowDrift', x, z, k * 95, scale=s) for k, (x, z, s) in enumerate(((-7.6, 2.0, 1.0), (7.0, 2.0, .9), (-9.6, 23.8, 1.2), (12.0, 18.6, 1.0), (-3.6, 22.9, .8), (8.4, 23.8, 1.1)))]; [R.put('Castle/Crystal%d' % (k % 2), x, z, k * 40, scale=s, Crystal='#9adcff*0.4') for k, (x, z, s) in enumerate(((-9.4, 23.2, 1.6), (9.0, 23.0, 1.4), (-12.2, 5.4, 1.1), (5.8, 23.4, 1.2), (-6.0, 22.8, 1.1), (12.4, 17.6, 1.1)))]; [R.put('Room/LogSeat', x, z, k * 60, sit=.45) for k, (x, z) in enumerate(((-7.6, 11), (7.5, 17.6), (6.2, 20.2), (-6.8, 19.4)))]
    R.float('SkatesAir', -2.2, -.9, 13.2, 60, 'Glide', 1.2); R.float('Islet22', -4.4, 3.4, 17.6, 30, 'Drift', 1.2, Leaf='#6fa8a0', Glow='#c8f0ff*0.8', Petal='#ffffff'); [R.float('Room/Icicles%d' % (k % 2), -9 + k * 1.9, 6.7 - .02 * (k - 5) ** 2, 4 + (k * 6.1) % 19, k * 30, '', 1.2, Crystal='#c0eaff*0.3') for k in range(11)]; R.sprites(1, ((-3.4, 1.8, 8.8), (3.2, 1.6, 12.2), (0, 2.6, 15.6), (-6.4, 2.6, 14.8), (5.8, 2.4, 18.8), (2.2, 1.8, 20.6)), '#e8f8ff*0.9'); R.float('CandleRing', 0, 4.6, 11, 0, 'Drift', 1.3, Glow='#a0e8ff*1'); R.mark('snow', 0, 14, 0, 5.4, r=9); R.float('RuneRing2', 0, -.86, 14.6, 0, 'Spin', 3.6, Glow='#9adcff*0.7'); R.float('Room/Cloud', 3.4, 4.7, 7.6, 40, 'Cloud', 1.2, Paint='#d8ecff'); R.float('Room/Cloud', -4.8, 4.9, 20, 100, 'Cloud', 1.1, Paint='#d8ecff')
    R.lamp(0, 4.6, 14, '#a8dcff', 15, 1.3); R.lamp(0, 3.4, 4, '#ffe0c0', 11, 1.1); R.lamp(10, 1.6, 6, '#ffc080', 7, 1.4); R.lamp(9.6, 5.4, 6, '#ffd8a0', 8, 1.1); R.lamp(0, 3.0, 21, '#8fd0ff', 11, 1.3)


def storm(L, i):
    R = _class(L, i, 2, 2, Floor='StormSlate', Floor2='MosaicW', Side='Stone', Step='Stone', Paper='BoltPaper', Ceil='Stars', Trim='Trim', Wood='Beams', Deck='Planks'); c = R.c
    R.desks([(-3.6, 5.2, 8), (3.6, 5.2, -8)] + [(q * 9.5, z, -q * a) for q in (-1, 1) for z, a in ((8.0, 74), (12.4, 90), (16.8, 106))], c)
    R.sides('w7 w8 w0 w6 B0 P', 'w2+h4 w1 w8 w3 B1 P', glow='#d0a0ff*0.8', paint=c)
    R.put('Room/StormRod', 0, 13.2, 0, scale=1.15, solid=.4); [R.put('Room/StormRod', 2.6 * math.sin(a), 13.2 + 2.6 * math.cos(a), k * 90, scale=.62, solid=.3) for k, a in enumerate(np.radians((45, 135, 225, 315)))]; [R.float('BoltArc', x, 1.2 + 2.2, z, y, 'Flicker', .62, Glow='#ffe860*1') for x, z, y in ((.92, 14.1, 45), (-.92, 12.3, 45), (.92, 12.3, -45), (-.92, 14.1, -45))]; R.put('Room/StormOrrery', 6.4, 22.4, 200, scale=1.3, Crystal='#8fd0ff*0.7', solid=.8); R.put('Street/BarrelRain', -6.6, 21.8, 0); R.put('Street/BarrelRain', -7.6, 22.4, 60); R.put('Heap9', 7.6, 20.4, 60, Glow='#ffe860*1')
    for q in (-1, 1):                                                                                   # the gallery: glasses, kites, whoever's on watch
        R.put('ScopeSmall', q * 11.2, 8.6, -q * 90, up=3.4, solid=.5); R.put('Room/SeatBench', q * (half(12) - .7), 12, -q * 90, up=3.4, scale=1.3, sit=.62, Paint=c); R.put('Heap%d' % (7 if q > 0 else 6), q * 11.6, 15.6, 30, up=3.4, Paint=c); R.put('Divider1', q * 11.0, 4.8, 90 + q * 10, up=3.4); R.put('LampTall', q * 12.0, 6.3, up=3.4, Cloth='#e0c8ff', Glow='#e8d0ff*0.9')
    [R.put('Room/GardenBench', x, 1.9, 0, up=3.4, sit=.5) for x in (-6.6, 6.6)]; R.put('GlobeBig', 0, 2.2, 0, up=3.4, solid=.7, scale=.9); [R.float('Kite%d' % (k % 3), x, y, z, a, 'Sway', 1.35) for k, (x, y, z, a) in enumerate(((-6.8, 5.6, 6.2, 150), (6.6, 5.4, 8, 210), (-7.4, 4.9, 14.6, 120), (7.6, 5.7, 15.8, 240), (2.6, 5.9, 5.0, 190), (-2.4, 5.8, 20.4, 170)))]
    [R.float('Room/Cloud', x, y, z, k * 60, 'Cloud', 1.1, Paint='#7a72b0') for k, (x, y, z) in enumerate(((-6.6, 4.3, 21.9), (4.4, 6.0, 10.8), (-4.6, 5.9, 11.6), (0, 6.2, 17.2), (6.8, 4.6, 19.6)))]; R.mark('rain', -7.0, 22.0, 0, 3.8, r=.8); R.sprites(2, ((-5.4, 2.4, 8.4), (5.2, 2.8, 10.6), (-6.4, 2.6, 16.8), (6.2, 2.3, 17.4), (0, 3.6, 8.2), (2.2, 2.4, 20.8)), '#ffe860*1'); R.float('RuneRing1', 0, 1.23, 13.2, 0, 'Spin', 3.3, Glow='#c8a0ff*0.8')
    R.lamp(0, 5.0, 13, '#c8a0ff', 15, 1.5); [R.lamp(q * 9.4, 2.6, 11, '#ffd8a0', 10, 1.0) for q in (-1, 1)]; R.lamp(0, 5.2, 2.6, '#ffd8a0', 10, 1.0); R.lamp(0, 3.4, 21, '#b090ff', 12, 1.4)


def life(L, i):
    R = _class(L, i, 3, 11, Leaf='LeafRoom', Bark='Bark', Floor='Brick', Grass='Grass', Bed='Bed', Rock='Rock', Water='Water', Side='Earth', Step='Planks', Paper='Ivy', Ceil='CeilWood', Trim='Beams', Wood='Beams', Deck='Planks'); c = R.c; g = dict(Leaf='#6fc04a', Pot='#d88a5c', Petal='#ff9ac8', Tuft='#8ed05a')
    R.desks([(-5.6, 5.4, 8), (-2.9, 8.4, 4), (-6.2, 9.2, 14), (-3.2, 12.4, 2), (-6.4, 13.4, 14), (6.7, 13.6, -24), (6.4, 4.6, -6), (-4.6, 16.8, 10)], c)
    [R.put('VegBed%d' % (k % 2), q * 9.9, z, 90, scale=(1.0, 1, .9), solid=.9, **g) for k, (q, z) in enumerate(((-1, 10.4), (-1, 13.4), (-1, 16.4), (1, 17.4), (1, 20.2)))]; R.wallside('PotBench', -1, 11.4, up=1.0, off=.75, solid=.9, **g); R.wallside('PotBench', 1, 15.5, up=1.0, off=.75, solid=.9, **g); [R.put('Street/Skep', q * (half(z) - 1.0), z, -q * 90, solid=.7) for q, z in ((-1, 14.2), (-1, 15.4), (1, 18.6))]
    [R.put('DancePlant%d' % (k % 2), x, z, a, name='Dance', loose=True, scale=s, **g) for k, (x, z, a, s) in enumerate(((-9.6, 6.0, 120, 1.2), (-9.4, 19.0, 100, 1.3), (5.8, 19.6, 210, 1.2), (8.0, 10.2, 250, 1.1), (-1.9, 18.0, 170, 1.0), (4.9, 7.0, 200, 1.0), (9.3, 13.0, 260, 1.25)))]; R.sides('w4+h9 p1+p0 _ _ p0+p1 B0', 'w2+h0 p0 p1 _ _ B1', glow='#b0ffb0*0.7', paint=c)
    [R.put('Land/Fern%d' % (k % 2), x, z, k * 70, scale=1.1, Leaf='LeafGreen') for k, (x, z) in enumerate(((5.6, 11.8), (-.9, 21.0), (2.8, 19.6), (5.9, 15.4), (12.2, 8.6), (8.6, 5.0), (6.2, 22.2), (-6.4, 22.0)))]; [R.put('Green/' + m, x, z, k * 50, scale=s, **g) for k, (m, x, z, s) in enumerate((('BushBloom0', -7.4, 21.2, 1.0), ('Flowers0', 2.9, 14.4, 1.0), ('Reeds0', 11.6, 6.4, 1.0), ('Flowers2', -8.2, 7.8, 1.0), ('Sunflowers0', 8.6, 22.6, 1.0), ('Shrooms1', -3.4, 21.9, 1.3), ('Shrooms0', 7.0, 9.9, 1.2), ('Reeds1', 5.8, 8.0, .9), ('Flowers1', -5.0, 21.4, 1.1), ('LilyPads0', 10.0, 7.2, .7), ('BushBloom1', 11.9, 11.0, .9), ('Tuft1', .9, 12.6, 1.2), ('Tuft0', 4.4, 12.6, 1.1)))]; [R.put('GlowCaps%d' % (k % 2), x, z, k * 40, scale=1.5, Glow='#a8ffb0*0.9') for k, (x, z) in enumerate(((-11.9, 20.4), (12.4, 21.0), (3.0, 22.4), (-9.0, 22.6)))]
    [R.float('WaterCan', x, R.y(x, z) + .5, z, a, 'Pour', 1.2, Paint=p) for x, z, a, p in ((-10.2, 11.9, 40, '#e87a5a'), (9.9, 18.6, 200, '#5a9ad0'), (-9.8, 17.6, 120, '#ffd070'))]; [R.hang(k, x, z, 7.1, s) for k, x, z, s in ((4, -7.4, 6, 1.4), (4, 6.8, 9, 1.4), (2, -2.6, 9.6, 1.3), (4, -6.6, 16, 1.3), (2, 4.6, 16.6, 1.3), (4, 0, 5, 1.2), (4, 9.6, 14, 1.2))]; [None for k, (x, z) in enumerate(())]
    R.sprites(3, ((-4.4, 1.9, 7), (3.4, 1.6, 9.8), (-7.6, 2.2, 15.2), (6.8, 2.2, 16.6), (-1.6, 2.6, 14.4), (4.6, 2.4, 21), (-3.0, 2.2, 20.4)), '#c8ffa0*1'); R.moths(6, seed=20, glow='#c0ff90*1', y=(2.2, 4.8)); R.float('Islet21', 7.6, 4.2, 11.6, 40, 'Drift', 1.5, Leaf='#6fc04a', Petal='#ff9ac8', Glow='#ffd070*1'); R.float('Islet20', -8.4, 4.4, 19.0, 100, 'Drift', 1.4, Leaf='#6fc04a', Petal='#ffd070', Glow='#ffd070*1'); R.mark('pollen', 0, 14, 0, 2.5, r=10, colour='#e0ff90'); None
    R.lamp(-3, 5.2, 9, '#ffe8b0', 15, 1.4); R.lamp(5, 4.8, 15, '#e0ffb0', 13, 1.3); R.lamp(0, 3.6, 21, '#c8ff9a', 11, 1.5)


def death(L, i):
    R = _class(L, i, 4, 1, Floor='CryptFlags', Floor2='CavePave', Side='Stone', Step='CavePave', Bed='Cave', Water='Water', Paper='GhostPaper', Ceil='Cave', Trim='Stone', Wood='Beams'); c = R.c
    R.desks([(q * 6.2, z, -q * 5) for z in (8.2, 11.9, 15.6) for q in (-1, 1)] + [(-6.4, 19.2, 24)], '#5a8a78', 1)
    for q in (-1, 1):
        for z in (10.4, 14.6):
            R.put('Sarcoph', q * (half(z) - 1.35), z, 0, scale=1.0, solid=.9, Glow='#8fffb0*0.9')
        R.put('CandleBank', q * (half(12.5) - .75), 12.5, -q * 90, solid=.9, Flame='#a0ffc0*1'); R.put('CandleBank', q * (half(17.2) - .75), 17.2, -q * 90, scale=1.1, solid=.9, Flame='#a0ffc0*1'); R.put('Street/Headstone%d' % (q > 0), q * 4.0, 22.9, 180, scale=1.2, solid=.9); R.put('Room/Bust', q * 10.7, 21.9, -q * 120, scale=1.1); R.put('Street/Candles%d' % (q > 0), q * 3.6, 6.2, 0, scale=1.4, Flame='#a0ffc0*1'); R.put('Street/Candles0', q * 3.5, 13.4, 50, scale=1.4, Flame='#a0ffc0*1')
    R.sides('w2+h8 w3 _ _ _ K0', 'w5+h0 w8 _ _ _ K1', glow='#8fffb0*0.8', paint='#5a8a78'); R.put('Lectern2', -1.6, 20.4, 180, Paint='#4a5a78'); [R.put('Room/BeastSkull', x, z, a, scale=.8, Glow='#8fffb0*1') for x, z, a in ((4.8, 20.8, 200), (8.4, 20.6, 230))]; [R.put('GlowCaps%d' % (k % 2), x, z, k * 60, scale=1.3, Glow='#a0ffd0*0.9') for k, (x, z) in enumerate(((8.6, 17.4), (4.4, 21.2), (-9.0, 21.2), (-9.0, 6.2), (9.0, 6.2)))]
    R.sprites(4, ((-3.8, 1.9, 9.4), (4.0, 2.2, 12.8), (-6.6, 2.2, 17.2), (6.6, 1.2, 19.0), (0, 2.0, 16.6), (-10.8, 2.4, 12.6), (10.6, 2.6, 10.2), (1.4, 3.4, 6.6)), '#a0ffd0*1', 1.7); [R.float('CandleRing', x, 4.2, z, x * 40, 'Drift', 1.2, Glow='#a0ffc0*1') for x, z in ((0, 8.4), (0, 14.2), (-6.4, 13), (6.4, 9.6))]; [R.float('Room/BeastSkull', -6 + 4 * k, 5.0, 9 + 4 * (k % 2), 180, 'Drift', 1.0, Glow='#8fffb0*1') for k in range(4)]; R.float('RuneRing2', 0, -1.31, 18.2, 0, 'Spin', 2.4, Glow='#8fffc0*0.8'); R.float('Shards', 6.4, 1.6, 19.0, 0, 'Spin', 1.1, Crystal='#a0ffd0*0.6'); R.mark('mist', 0, 16, 0, -1.2, r=6, colour='#9affd0')
    R.lamp(0, 4.2, 8, '#a890ff', 13, 1.2); R.lamp(0, 1.8, 18, '#80ffb8', 13, 1.6); [R.lamp(q * 11, 1.8, 13, '#90ffc0', 9, 1.2) for q in (-1, 1)]; R.lamp(6.4, .6, 19, '#80ffd8', 6, 1.4)


def myth(L, i):
    R = _class(L, i, 5, 2, Floor='ScaleMosaic', Floor2='Sand', Side='Stone', Step='Stone', Paper='BeastPaper', Ceil='CeilPlum', Trim='Trim', Wood='Beams', Deck='Planks'); c = R.c; C = np.array([0, 0, 16.4])
    R.desks([(*(C + pt(7.7, a))[[0, 2]], a + 180) for a in (152, 208, 112, 248)] + [(*(C + pt(10.8, a))[[0, 2]], a + 180) for a in (164, 196, 139, 221)], c)
    R.put('PopBook', -6.4, 22.0, 150, scale=1.0, solid=.8, Paint='#e8542c'); R.put('Puppets', 6.9, 21.8, 200, scale=1.1, solid=.9, Cloth='#c84a72'); [R.put('Room/BeastStatue', x, z, a, scale=1.1, solid=.9, Glow='#fff0a0*0.8') for x, z, a in ((-9.6, 12.2, 90), (-10.4, 19.4, 110), (9.0, 14.6, 270))]
    R.sides('w9 K0 S+b w9+h0 S+f B0', 'w2+t w1+h7 w9+h6 _ w0 B1', glow='#ffe0a0*0.8', paint=c)
    R.put('Wardrobe', half(5.2) - .75, 5.2, -90, up=3.3, solid=.9, Paint='#8a2a50', Glow='#ffe080*1'); [R.put('HatStand', x, z, k * 60, up=3.3, scale=1.0, Paint=p, Cloth=q) for k, (x, z, p, q) in enumerate(((11.5, 7.6, '#c84a72', '#ffd070'), (10.9, 11.8, '#3a9a92', '#e8604c')))]; R.put('Room/Trunk', 12.0, 9.6, 260, up=3.3, solid=.9); R.put('Vanity', half(12.2) - .3, 12.0, -90, up=3.3, scale=.9, Paint='#e8c040'); R.put('Heap2', 11.0, 9.4, 20, up=3.3); R.put('Room/ArmChair', 11.1, 5.6, 200, up=3.3, sit=.52, Paint='#8a2a50')
    R.sprites(5, ((-3.4, 1.6, 13.6), (3.0, 1.9, 15.0), (-6.2, 2.6, 18.6), (5.4, 2.8, 18.8), (0, 2.8, 10.4), (8.0, 2.2, 9.2)), '#ffe080*1', 1.7); [R.float('Room/Tome', -7 + k * 2.8, 4.6 + (k % 3) * .6, 6 + (k * 5.3) % 13, k * 63, 'FloatingBook', 1.0, Paint=('#4a6ae0', '#c84a72')[k % 2]) for k in range(6)]; R.float('BookFlock', 0, 5.6, 9, 120, 'Flock', 1.0); [R.float('Constel%d' % k, x, 5.4, z, a, 'Drift', 1.0, Glow='#ffe890*1') for k, x, z, a in ((3, -6.6, 9.4, 40), (1, 6.4, 17.2, 150))]; R.float('RuneRing0', 0, -.77, 15.4, 0, 'Spin', 3.4, Glow='#ffe080*0.8')
    R.lamp(0, 5.2, 14, '#ffe0a0', 16, 1.4); R.lamp(0, 3.6, 21, '#ffd070', 12, 1.5); R.lamp(11.2, 5.6, 8, '#ffb0c0', 9, 1.2); R.lamp(-9.6, 3.4, 8, '#ffc890', 9, 1.0)


def balance(L, i):
    R = _class(L, i, 6, 3, Floor='SunMoonTiles', Floor2='SunFloor', Ring='MoonFloor', Side='Stone', Step='Stone', Paper='DunePaper', Ceil='Stars', Trim='Trim', Wood='Beams'); c = R.c
    R.desks([(q * x, z, -q * 4) for z in (10.9, 14.5) for q in (-1, 1) for x in (5.0, 8.8)], c)
    for q, col in ((-1, '#ffd070'), (1, '#8fb8ff')):
        R.put('Room/SandTemple', q * 5.6, 7.3, q * 40, solid=.9); R.put('Room/GiantHourglass', q * 10.4, 18.6, 0, scale=1.25, solid=.9, Glow=col + '*0.5'); R.put('Room/GiantHourglass', q * 11.0, 8.0, 0, scale=1.1, solid=.9, Glow=col + '*0.5'); [R.float('StoneStack', q * x, R.y(q * x, z) + .1, z, k * 60, 'Drift', 1.15, Glow=col + '*1', Leaf='#6fc04a') for k, (x, z) in enumerate(((7.4, 7.2), (6.4, 18.8), (3.2, 21.8)))]; R.put('Heap%d' % (1 if q < 0 else 7), q * 8.6, 18.4, 50, Glow='#ffd070*0.8'); R.lamp(q * 7, 3.6, 12.5, '#ffd890' if q < 0 else '#90b0ff', 12, 1.6)
        [R.float('Room/BalanceRing', q * 6.6, 4.3, z, 0, 'Spin', 1.6, Crystal=col + '*0.6') for z in (10, 16)]
    R.sides('w6+t B0 w7+h7 K0 w3+f B1', 'w2+h0 B1 w1+b K1 w8+p1 P', glow='#ffd890*0.8', paint=c); R.sprites(6, ((-5.4, 2.8, 9), (-8.8, 3.0, 13), (-4.2, 2.6, 16.8), (5.2, 1.6, 9.4), (8.8, 1.4, 13.4), (4.4, 1.2, 16.6)), '#ffe080*1'); R.float('RuneRing2', 0, .02, 13.0, 0, 'Spin', 2.0, Glow='#ffe0a0*0.8'); R.float('Constel4', 0, 4.6, 9.6, 0, 'Drift', 1.0, Glow='#ffe890*1'); R.put('Rug1', 0, 5.4, 0, .012, scale=(.8, 1, .7), Cloth='Carpet' + 'Balance'); R.lamp(0, 3.4, 20.6, '#ffe0a0', 11, 1.3); R.lamp(0, 4.4, 5, '#ffe0c0', 10, 1.0)


CLASSES = (fire, ice, storm, life, death, myth, balance)


# ------------------------------------------------------------------ everywhere else on the ground floor
def corner(R, x, z, yaw, c, k, up=None, couch=True, r=2.0, lamp=True, rug=True):
    """Somewhere to talk: a sofa and chairs round a low table with the last people's things still on it, a rug, a lamp, something dropped."""
    at = lambda dx, dz: (lambda p: (x + p[0], z + p[2]))(pt(dz, yaw) + pt(dx, yaw + 90))
    if rug:
        R.put('Rug0', *at(0, .9), k * 45, .012 + .002 * (k % 3), up, r * .52, Paint=c)
    couch and R.put('Room/Couch', *at(0, -.25), yaw, 0, up, 1.12, sit=.55, Paint=c, solid=.9); R.put('Room/TeaTable', *at(.1, 1.0), k * 30, 0, up, 1.05, solid=.8); R.put('Litter%d' % ((k * 5 + 1) % 12), *at(.1, 1.0), k * 50, .93, up, .8, Paint=c, Glow='#ffd070*0.8')
    R.put('Room/ArmChair', *at(-1.7, 1.2), yaw + 104 + k % 3 * 8, 0, up, 1.0, sit=.52, Paint=c); R.put('Room/' + ('ArmChair' if k % 2 else 'TubChair'), *at(1.75, 1.3), yaw - 104 - k % 4 * 6, 0, up, 1.0, sit=.52, Paint=c)
    lamp and R.put('LampTall', *at(1.45, -.35), 0, 0, up, Cloth='#ffe0b0', Glow='#ffd070*1'); R.put('Heap%d' % ((k * 3 + 2) % 10), *at(-1.6, -.2), k * 40, 0, up, .85, Paint=c, Glow='#ffd070*0.8')


def mirrors(L, i=0):
    R = Room(L, i, 'Mirrors', 3, Floor='Chequer', Floor2='MosaicW', Side='Trim', Step='Trim', Paper='SwanPaper', Ceil='Stars', Trim='Trim', Wood='Beams')
    R.far('MirrorBig0', 0, 2.42, scale=(1.55, 1.15, 1), off=.48)
    with R.here():
        L.mark('mirror', (0, 3.02, 25.34), 0, w=9.3, h=3.68, group='Hall')
        for q in (-1, 1):
            for z in (7.4, 15.1):
                x = q * (half(z) - .45); L.put('Starfall/MirrorBig1', (x, 2.62, z), -q * 90, 1.12); L.mark('mirror', (x - q * .05, 2.62, z), q * 90, w=2.7, h=3.8, group='Nook%d%d' % (q > 0, z > 10))
    for k, (q, z) in enumerate(((-1, 7.4), (1, 7.4), (-1, 15.1), (1, 15.1))):
        c = ('#8a5cf0', '#c84a72', '#3a9a92', '#ffb050')[k]; R.put('Room/Couch', q * 9.4, z, q * 90, scale=1.12, sit=.55, Paint=c, solid=.9); R.put('Rug0', q * 10.7, z, 0, .012, scale=.85, Paint=c); R.put('SideTab', q * 9.4, z + 1.5, k * 50, Paint=c, Glow='#ffd070*1'); R.put('LampTall', q * (half(z) - .9), z - 2.4, Cloth='#ffe0f0', Glow='#ffd0f0*1'); R.put('Heap%d' % (2, 8, 0, 3)[k], q * (half(z) - 1.2), z + 2.3, k * 70, Paint=c, scale=.85); R.put('FloorCushion%d' % (k % 3), q * 9.0, z - 1.7, k * 40, scale=1.2, Paint=c, Cloth='#ffe8c8'); R.mark('seat', q * 9.0, z - 1.7, q * 90, h=.28); R.put('Curtain2', q * 8.05, z + (3.45 if k < 2 else -3.5), 90, 2.9, scale=(.9 if k < 2 else .9, .92, 1), Cloth=c); R.wallside('WallBit%d' % (2, 9, 1, 3)[k], q, z + (2.55 if z < 10 else 2.9), 2.3, .36, scale=.72, Paint=c, Glow='#ffd070*0.7', Crystal='#8fe0ff*0.6')
    for q in (-1, 1):
        R.far('Vanity', q * 10.6, scale=1.0, Paint='#c84a72', off=.05); R.put('Room/Stool', q * 10.6, 24.1, 0, sit=.55); R.put('Wardrobe', q * 12.9, 22.2, -q * 90, solid=.9, Paint=('#8a5cf0', '#c84a72')[q > 0], Glow='#ffe080*1'); R.put('HatStand', q * 8.6, 23.9, q * 40, Paint=('#c84a72', '#3a9a92')[q > 0], Cloth='#ffd070'); R.put('Swag', q * 5.9, 25.75, 180, 0, scale=(.62, .98, 1), Cloth='#8a3ac0'); R.put('PlantTall%d' % (q > 0), q * 7.0, 19.0, q * 30, scale=1.1, Pot='#ffd070', Paint='#8a5cf0', Leaf='#6fc04a', Glow='#ffd070*1'); R.put('Divider1', q * 5.4, 2.2, q * 14); R.put('Room/FernUrn', q * 3.3, 1.9, 0, scale=.9, Leaf='#5cb85c'); R.front('WallBit%d' % (5 if q < 0 else 1), q * 4.6, 3.0, scale=.95, Paint='#8a5cf0', Glow='#ffd070*0.7')
        R.put('Room/SeatBench', q * 4.6, 19.0, 180, scale=1.4, sit=.62, Paint='#8a5cf0')
    R.float('DiscoStar', 0, 5.6, 11.2, 0, 'Spin', 1.2, Crystal='#ffb0e8*0.6'); R.float('RuneRing0', 0, -.47, 11.2, 0, 'Spin', 4.6, Glow='#d0a0ff*0.7'); [R.float('Shards', q * 5.4, 2.6, z, k * 60, 'Spin', 1.3, Crystal='#c8a8ff*0.5') for k, (q, z) in enumerate(((-1, 5.6), (1, 5.6), (-1, 16.6), (1, 16.6)))]; [R.float('BubbleW%d' % (k % 3), x, y, z, k * 50, 'Drift', 1.5, Glow='#fff0a0*1') for k, (x, y, z) in enumerate(((-3.2, 3.4, 8.2), (3.6, 4.2, 9.6), (-4.0, 4.4, 14.2), (2.4, 3.6, 15.4), (0, 4.6, 19.6)))]; R.moths(9, seed=5, glow='#ffc0f0*1', y=(2.8, 4.8)); [R.float('CandleRing', q * 10.6, 4.4, z, z * 9, 'Drift', .9, Glow='#ffd0a0*1') for q in (-1, 1) for z in (7.4, 15.1)]; R.float('Constel2', 0, 5.0, 17.4, 0, 'Drift', 1.1, Glow='#ffe890*1'); R.mark('sparks', 0, 11.2, 0, .5, r=5, colour='#e8c0ff')
    R.lamp(0, 5.2, 19, '#fff0e0', 15, 1.5); R.lamp(0, 5.0, 8, '#d8c0ff', 13, 1.2); [R.lamp(q * 10.6, 3.4, 11.2, '#ffd8c0', 11, 1.2) for q in (-1, 1)]; R.mark('lampswitch', 3.4, 1.2, 0, 1.4, group='Mirrors')


def observatory(L, i=1):
    R = Room(L, i, 'Observatory', 4, Floor='StarChart', Floor2='StarFloor', Side='Trim', Step='Planks', Deck='Planks', Paper='Stars', Ceil='Stars', Trim='Trim', Wood='Beams'); c = '#5a6ad0'
    R.put('BigScope', 0, 16.6, 0, scale=1.15, solid=.4, Glass='#8fe0ff*0.8'); R.float('SkyModel', 0, 9.8, 6.6, 0, 'Spin', 1.1, Glow='#ffe080*1', Paint='#8a5cf0'); R.mark('npc', 4.9, 11.6, 190, key='Wick'); [R.mark('point', x, z, 0, key='Lens', n=k) for k, (x, z) in enumerate(((-10.6, 13.6), (10.6, 15.4), (-11.0, 19.6)))]; R.mark('point', 8.6, 21.2, 180, key='CipherWheel')
    R.float('RuneRing2', 0, -.57, 6.4, 0, 'Spin', 3.0, Glow='#8fc0ff*1'); [R.float('Constel%d' % k, x, y, z, a, 'Drift', s, Glow='#ffe890*1') for k, x, y, z, a, s in ((0, -4.4, 5.2, 7.6, 60, 1.2), (3, 4.8, 4.6, 7.0, -60, 1.2), (1, -5.6, 11.6, 16, 40, 1.5), (4, 6.2, 11.2, 14, -40, 1.4), (2, 0, 12.4, 19.6, 0, 1.6))]; [R.put('FloorCushion%d' % (k % 3), 2.5 * math.sin(a), 6.4 + 2.5 * math.cos(a), math.degrees(a), scale=1.15, Paint=('#5a6ad0', '#8a5cf0', '#ffd070')[k % 3], Cloth='#c8d8ff') for k, a in enumerate(np.linspace(0, math.tau, 7)[:-1])]; [R.mark('seat', 2.5 * math.sin(a), 6.4 + 2.5 * math.cos(a), math.degrees(a) + 180, h=.28) for a in np.linspace(0, math.tau, 7)[:-1]]
    R.sides('_ r+t w7+d w6+h7 B0 _', '_ w0+d r+h1 K1 w7+t _', glow='#8fe0ff*0.7', paint=c); R.put('GlobeBig', -5.4, 12.0, 0, solid=.8); R.put('Room/StormOrrery', 5.8, 21.6, 200, scale=1.4, Crystal='#8fd0ff*0.7', solid=.8); R.put('Cauldron', -5.0, 21.8, 0, scale=.8, solid=.8, Glow='#8fb0ff*1'); R.put('PlantTall1', 4.4, 2.0, 0, Pot='#5a6ad0', Paint=c, Leaf='#6fc04a', Glow='#c8e0ff*1'); R.put('PlantTall0', -4.4, 2.0, 0, Pot='#5a6ad0', Paint=c, Leaf='#6fc04a'); corner(R, -8.4, 3.4, 60, '#8a5cf0', 3); corner(R, 8.4, 3.4, -60, '#5a6ad0', 4); R.put('Lectern2', 0, 11.2, 180, 0, Paint=c)
    [table(R, x, z, c, k, 2, r=1.1) for k, (x, z) in enumerate(((-3.6, 23.4), (3.2, 23.6)))]; R.put('Divider0', 9.0, 7.6, 78, solid=.9, Paint=c, Glow='#8fe0ff*0.6'); R.put('Divider0', -9.0, 7.6, 102, solid=.9, Paint=c, Glow='#8fe0ff*0.6')
    for q in (-1, 1):                                                       # the walk above
        for k, z in enumerate((5.2, 9.0, 13.0, 17.0, 20.8)):
            m = ('ScopeSmall', 'Room/BookShelf0', 'Room/WritingDesk', 'ScopeSmall', 'Room/BookShelf1')[(k + (q > 0) * 2) % 5]; d = dict(ScopeSmall=1.6).get(m, .4 if 'Shelf' in m else .75); R.put(m, q * (half(z) - d), z, -q * 90 if m != 'ScopeSmall' else q * 60, up=7.5, solid=.8, Glow='#8fe0ff*0.6', **({} if 'Shelf' in m or 'Desk' in m else {}))
        R.put('Room/ArmChair', q * (half(11) - 1.2), 11.2, -q * 90, up=7.5, sit=.52, Paint=c); R.put('Heap%d' % (1 if q < 0 else 7), q * (half(15) - .9), 15.1, 40, up=7.5, Paint=c, Glow='#ffd070*0.8'); R.put('LampTall', q * (half(7) - .8), 7.0, up=7.5, Cloth='#c8d8ff', Glow='#c8e0ff*1'); [R.wallside('WallBit%d' % k, q, z, 2.4, 7.5, scale=1.1, Paint=c, Glow='#ffd070*0.7', Crystal='#8fe0ff*0.6') for k, z in ((7, 7.2), (6, 13.0), (0, 18.9))]
    [R.put('ScopeSmall', x, 24.6, a, up=7.5) for x, a in ((-4.4, 20), (0, 0), (4.4, -20))]; R.moths(8, seed=9, glow='#a0d0ff*1', y=(3, 11)); [R.float('Moth0', x, y, z, 0, 'Flutter', 1.2, Glow='#a0d0ff*1') for x, y, z in ()]; [R.float('BubbleW2', x, y, z, 0, 'Drift', 1.8, Glow='#fff0a0*1') for x, y, z in ((-7.4, 8.8, 8), (7.0, 9.6, 18.6), (-2.6, 10.6, 21))]; R.float('Islet20', 5.6, 10.6, 19.8, 40, 'Drift', 1.7, Leaf='#6fc04a', Petal='#ffd070', Glow='#ffd070*1'); R.mark('sparks', 0, 6.4, 0, 1, r=3, colour='#a0c8ff')
    R.lamp(0, 9.0, 8, '#ffe0a0', 17, 1.6); R.lamp(0, 5.4, 18, '#a0b8ff', 14, 1.4); R.lamp(0, 1.8, 6.4, '#80a8ff', 9, 1.5); R.lamp(0, 11, 20, '#ffd8a0', 14, 1.1)


def games(L, i=7):
    R = Room(L, i, 'Games', 2, Floor='SuitFloor', Floor2='Rug', Side='Beams', Step='Planks', Deck='Planks', Paper='SuitPaper', Ceil='CeilMoss', Trim='Beams', Wood='Beams'); c = '#c84a30'
    for x, z in ((-7.6, 9.1), (-4.2, 9.1)):
        R.put('FourBoard', x, z, 90, Paint='#3a68d8', solid=.8, scale=.92); R.mark('fours', x, z, 90); [R.put('Room/Stool', x + g * 1.35, z, 0, sit=.62) for g in (-1, 1)]
    R.put('Room/Couch', -5.9, 5.7, 0, scale=1.15, sit=.55, Paint='#3a9a50', solid=.9); R.put('Room/Couch', -5.9, 12.5, 180, scale=1.15, sit=.55, Paint='#3a9a50', solid=.9); [R.put('FloorCushion%d' % (k % 3), x, z, k * 60, scale=1.15, Paint=('#ffb050', '#c84a72', '#5a6ad0')[k % 3], Cloth='#ffe8c8') for k, (x, z) in enumerate(((-8.6, 6.0), (-3.4, 6.0), (-8.6, 12.4), (-3.3, 12.4)))]; R.put('SideTab', -7.5, 5.7, 20, Paint=c, Glow='#ffd070*1'); R.put('Heap6', -4.2, 12.6, 30)
    R.put('Sight/CardTable', 5.9, 7.7, 0, scale=.66, Paint='#2a8a50', solid=.6); [R.put('Room/SideChair', 5.9 + 1.85 * math.sin(a), 7.7 + 1.85 * math.cos(a), math.degrees(a) + 180, sit=.5, Paint='#3a9a50') for a in np.radians((20, 80, 140, 200, 260, 320))]; R.float('CardStorm', 5.9, 1.4, 7.7, 0, 'Spin', 1.25); R.put('Room/RoundTable', 5.9, 11.7, 0, scale=1.05, solid=.8); R.mark('dice', 5.9, 11.7, 0); [R.put('Room/SideChair', 5.9 + 1.3 * math.sin(a), 11.7 + 1.3 * math.cos(a), math.degrees(a) + 180, sit=.5, Paint=c) for a in np.radians((45, 135, 225, 315))]; R.put('Heap9', 8.6, 12.3, 70, Glow='#ffd070*1'); R.put('SideTab', 8.5, 5.6, 50, Paint=c, Glow='#ffd070*1'); R.mark('mug', 3.4, 5.6, 0, .74)
    R.far('DartBoard', -8.4, 1.8, scale=1.15, off=.15); R.mark('darts', -8.4, 25.55, 180, 1.8); [R.far('Sight/SlotMachine', -4.6 + 1.7 * k, scale=.95, off=.65, solid=.9, Neon=('#ff5ac0*0.9', '#5ae0ff*0.9', '#ffd050*0.9')[k], Glow='#ffe080*0.9') for k in range(2)]; [R.put('Pinball', x, 21.4, 0, solid=.9, Paint=p, Glow='#ffe080*1') for x, p in ((7.8, '#8a2a80'), (9.6, '#2a6ad0'), (11.4, '#c84a30'))]; R.put('PetHouse1', -11.6, 19.0, 0, solid=.6, Glow='#ffe0a0*1')
    for k, (x, z) in enumerate(((7.6, 20.0), (11.4, 20.4), (9.2, 23.8))):
        R.put('ChessTable', x, z, 20 + k * 30, up=3.7, solid=.9); [R.put('Room/SideChair', x + 1.15 * math.sin(a), z + 1.15 * math.cos(a), math.degrees(a) + 180, up=3.7, sit=.5, Paint=c) for a in (math.radians(20 + k * 30), math.radians(200 + k * 30))]
    R.float('ChessAir', 9.3, 5.6, 21.8, 0, 'Drift', 1.4); R.put('Room/BookShelf0', half(23) - .4, 23.2, -90, up=3.7, Glow='#ffd070*0.6'); R.put('LampTall', 6.5, 18.7, up=3.7, Cloth='#ffd0a0', Glow='#ffd070*1'); R.wallside('WallBit1', 1, 20.6, 2.2, 3.7); R.put('Heap2', 12.6, 18.9, 30, up=3.7)
    R.sides('q+b w9+h6 B0 w5+l r+t _', 'w6+b B1 q+h7 w1+m _ _', paint=c); corner(R, -7.6, 1.9, 0, c, 5, couch=False, rug=False); corner(R, 7.6, 1.9, 0, '#3a9a50', 6, couch=False, rug=False); R.put('Rug1', 0, 9, 90, .012, scale=(2.6, 1, .8), Cloth='Rug'); [R.put('PlantTall%d' % (k % 2), x, z, k * 40, Pot='#c84a30', Paint=c, Leaf='#6fc04a', Glow='#ffd070*1') for k, (x, z) in enumerate(((-3.0, 2.0), (3.0, 2.0), (-3.4, 17.9), (3.6, 17.9)))]; R.put('Heap3', -6.6, 24.6, 20); [R.put('Room/BarStool', x, 21.3, 0, sit=.78) for x in (-6.2, -8.4)]; table(R, -8.4, 19.8, c, 3, 3); table(R, -3.2, 21.6, '#3a9a50', 15, 3)
    [R.hang(k, x, z, 6.9, 1.2) for k, x, z in ((1, -5.9, 9.1), (0, 5.9, 11.6), (5, -9.8, 16), (6, 0, 14.6), (1, 0, 5.6))]; R.moths(8, seed=14, y=(2.8, 5.2)); R.float('BubbleW1', -9.6, 4.6, 12, 0, 'Drift', 1.6, Glow='#fff0a0*1'); R.float('CandleRing', 5.9, 4.2, 9.6, 0, 'Drift', 1.4, Glow='#ffd070*1'); R.float('CandleRing', -5.9, 4.6, 14.6, 40, 'Drift', 1.2, Glow='#ffd070*1'); R.put('BroomSweep', 1.5, 14.8, 40, loose=True, name='Sweep')
    R.lamp(0, 5, 6, '#ffc080', 14, 1.3); [R.lamp(q * 5.9, 2.8, 10, '#ffc890', 10, 1.2) for q in (-1, 1)]; R.lamp(-6, 4, 21, '#ffb070', 12, 1.3); R.lamp(9.4, 6.2, 21.6, '#ffd8a0', 10, 1.2); R.lamp(9.4, 2.6, 21.6, '#c080ff', 8, 1.4)


def market_a(L, i=10):
    R = Room(L, i, 'MarketA', 7, Cloth='AwningCloth', Floor='Cobbles', Floor2='Planks', Side='Beams', Step='Planks', Deck='Planks', Paper='PeachStripe', Ceil='CeilMint', Trim='Beams', Wood='Beams')
    with R.here():
        ls.stand(L, (-9.4, .5, 10.4), 90, 'Hats & Robes', 0, '#c84a72'); ls.stand(L, (0, 1.0, 21.6), 180, 'Wands & Staves', 1, '#5a6ad0'); ls.stand(L, (9.4, .5, 10.4), -90, 'Potions & Remedies', 2, '#3a9a58')
    R.put('Wishing', 0, 9.6, 180, scale=.95, Paint='#8a5cf0', Glass='#8fe0ff*0.4', solid=.9); R.float('StarSpiral', 0, .4, 9.6, 0, 'Spin', 1.3, Glow='#8fe0ff*0.9')
    for k, (x, z, c) in enumerate(((-3.9, 5.2, '#c84a72'), (3.9, 5.2, '#3a9a58'), (-3.9, 14.4, '#5a6ad0'), (3.9, 14.4, '#ffb050'))):
        with R.here():
            ls.goods(L, R.p(x, z), k * 50, k, c)
    R.sides('w2+h3 P K0 w0+t w3+h9 _', 'w4+h9 P w8+p1 K1 w0+h3 _', glow='#ffe080*0.7', paint='#c84a72'); [R.put('HatStand', x, z, k * 60, scale=1.05, Paint=('#c84a72', '#ffd070', '#5a6ad0')[k], Cloth=('#8a5cf0', '#3a9a92', '#e8604c')[k]) for k, (x, z) in enumerate(((-7.4, 8.0), (-7.4, 12.6), (-11.8, 13.4)))]; R.put('Vanity', -half(7.4) + .3, 7.4, 90, Paint='#c84a72', scale=.95); R.put('Cauldron', 7.6, 7.6, 0, scale=.85, solid=.8, Glow='#8fff90*1'); R.put('Cauldron', 7.6, 13.0, 60, scale=.7, solid=.8, Glow='#ff90e0*1'); R.mark('steam', 7.6, 7.6, 0, 1.0, r=.4)
    [R.far('WandRack', x, 1.4, scale=1.25, Glow=g) for x, g in ((-3.4, '#ffe080*1'), (0, '#8fe0ff*1'), (3.4, '#ff9ae0*1'))]; [R.put('Heap%d' % h, x, z, k * 60, Paint='#5a6ad0', Glow='#ffd070*0.8') for k, (h, x, z) in enumerate(((7, -5.6, 24.4), (4, 5.6, 24.6), (3, -5.6, 19.4), (1, 5.8, 19.6), (0, -2.8, 2.0), (9, 2.8, 2.2)))]; R.put('SweetWall', -half(24.4) + .9, 24.0, 90, .0, scale=.86, solid=.9, Paint='#ff9ac8'); R.put('PotBench', half(24.2) - .7, 24.0, -90, solid=.9, Pot='#d88a5c', Leaf='#6fc04a')
    for k, (x, m) in enumerate(((-9.6, 'Wardrobe'), (-6.2, 'Room/PotionCabinet'), (-2.4, 'Room/BookShelf0'), (.4, 'WandRack'), (3.4, 'Room/BookShelf1'), (6.8, 'Room/PotionCabinet'), (10.0, 'Room/TallClock'))):                                       # over the shop
        R.put(m, x, 25.6 if m != 'Wardrobe' else 25.3, 180, 1.2 if m == 'WandRack' else 0, 3.9, 1.0, solid=.9, Paint='#5a6ad0', Glow='#ffe080*0.8')
    corner(R, -6.0, 23.0, 0, '#c84a72', 7, 3.9, couch=False); corner(R, 5.2, 23.0, 0, '#5a6ad0', 8, 3.9, couch=False); R.put('Heap3', .6, 23.2, 0, up=3.9); R.put('CarpetFly', 0, 13.6, 20, 1.5, loose=True, name='Carpet', scale=1.05, Cloth='#3a9a92'); R.mark('seat', 0, 13.6, 200, 1.5, h=.2)
    [R.float('Islet2%d' % k, x, y, z, k * 50, 'Drift', 1.5, Leaf='#6fc04a', Petal='#ff9ac8', Glow='#ffd070*1') for k, x, y, z in ((1, -4.6, 4.4, 9.6), (2, 4.8, 4.6, 8.4))]; [R.hang(k, x, z, 6.9, 1.2) for k, x, z in ((1, 0, 4.6), (1, -7.4, 16.4), (1, 7.4, 16.4), (2, 8.8, 7), (0, -9, 6.4), (6, 0, 16.4), (5, 3.6, 12))]; R.moths(9, seed=31, y=(2.8, 5.2)); [R.float('Moth%d' % k, x, 3.2, z, 0, 'Flutter', 1.2, Glow='#a0ff90*1') for k, (x, z) in enumerate(((8.4, 9), (9.8, 12.2)))]; [R.float('BubbleW%d' % (k % 3), x, y, z, 0, 'Drift', 1.4, Glow='#fff0a0*1') for k, (x, y, z) in enumerate(((7.8, 2.9, 8.0), (7.2, 3.6, 7.2), (8.0, 4.4, 7.6), (-2.2, 3.4, 10.8)))]; R.float('BookFlock', -2, 5.4, 19, 60, 'Flock', .9)
    R.lamp(0, 5, 6, '#ffd0a0', 14, 1.3); [R.lamp(q * 9, 3.6, 11, ('#ffb0c0', '#b0ffb0')[q > 0], 11, 1.4) for q in (-1, 1)]; R.lamp(0, 3.2, 21, '#a0b0ff', 11, 1.4); R.lamp(0, 6.2, 22.6, '#ffd8a0', 12, 1.2)


def market_b(L, i=14):
    R = Room(L, i, 'MarketB', 8, Floor='ClayTiles', Floor2='Planks', Ring='Velvet', Side='Beams', Step='Planks', Deck='Planks', Paper='FeatherPaper', Ceil='CeilSky', Trim='Beams', Wood='Beams')
    with R.here():
        ls.stand(L, (-6.4, .4, 9.0), 60, 'Familiars & Pets', 4, '#e8904c'); ls.stand(L, (7.1, -.6, 11.2), -90, 'Cards & Curios', 6, '#8a5cf0')
    [R.put('PetHouse0', x, z, a, solid=.5, scale=s, Paint=p, Leaf='#6fc04a') for x, z, a, s, p in ((-9.4, 14.6, 60, 1.0, '#e8604c'), (-11.9, 11.4, 80, 1.1, '#5a9ad0'), (-6.4, 16.6, 30, .95, '#ffd050'))]; [R.put('PetHouse1', x, z, a, solid=.6, Glow='#ffe0a0*1') for x, z, a in ((-9.6, 8.6, 0), (-12.2, 15.4, 40))]; [R.put('PetPerch0', x, z, k * 40, scale=1.15, Paint=c) for k, (x, z, c) in enumerate(((-12.0, 8.0, '#e8604c'), (-9.0, 17.6, '#3ab0c0'), (-5.8, 6.0, '#ffd050')))]; [R.put('PetPerch1', x, z, k * 80, scale=1.2, Paint='#e8904c') for k, (x, z) in enumerate(((-6.2, 12.6), (-10.0, 6.9)))]; R.put('Room/OwlPerch', -3.0, 5.6, 40); R.put('Room/OwlBody', -3.0, 5.6, 40, 1.62); R.put('Room/OwlHead', -3.0, 5.6, 30, 2.1)
    R.put('Heap9', -7.0, 18.8, 30, Glow='#ffd070*1'); R.put('Street/Sacks0', -5.4, 18.4, 50); R.put('Street/Hay', -11.4, 17.0, 20, scale=.8)
    R.put('Sight/CardCounter', 9.4, 8.4, 200, scale=1.0, solid=.9); R.float('CardStorm', 5.4, 1.6, 9.0, 0, 'Spin', 1.4); table(R, 5.6, 14.6, '#8a5cf0', 3, 4); table(R, 9.0, 14.4, '#c84a72', 15, 3); R.put('Rug0', 7.1, 11.5, 0, .012, scale=1.5, Paint='#6a48c0'); [R.put('Room/BookShelf%d' % (k % 2), half(z) - .4, z, -90, scale=1.05, Glow='#c8a0ff*0.8') for k, z in enumerate((7.17, 11.36))]
    R.sides('w4+t w8 w1 w5 w0+h9 K0', 'w9+m _ _ w7+t _ K1', paint='#e8904c'); [R.put('Room/Trunk', x, z, y, solid=.9) for x, z, y in ((11.8, 5.2, 260), (2.2, 17.4, 20))]
    R.put('SweetWall', -4.8, 25.4, 180, up=3.8, solid=.9, Paint='#ff9ac8'); R.put('SweetWall', .6, 25.4, 180, up=3.8, solid=.9, Paint='#8fd0ff'); R.put('SnackCart', 6.8, 24.0, 210, up=3.8, solid=.9, scale=1.1, Paint='#ff9ac8', Glass='#ffe8b0*0.6'); table(R, -9.6, 23.4, '#ff9ac8', 7, 3, up=3.8); table(R, 3.6, 22.8, '#8fd0ff', 8, 3, up=3.8); R.put('Mattresses1', 10.6, 23.6, 30, up=3.8, scale=.9, Paint='#ffd070'); R.put('LampTall', -12.4, 22.0, up=3.8, Cloth='#ffd0e8', Glow='#ffc0e0*1')
    R.put('Room/PotionCabinet', -8.6, 25.6, 180, solid=.9, Glow='#ffd070*0.8'); R.put('Room/BookcaseBig0', -3.4, 25.7, 180, scale=.55, Glow='#ffd070*0.6'); R.put('Vanity', 3.2, 25.6, 180, Paint='#8a5cf0'); R.put('Nook', 8.0, 25.75, 180, solid=True, Paint='#e8904c', Cloth='#e8904c', Paper='Stars', Glow='#ffd070*0.8'); [R.mark('seat', 8.0 + d, 24.7, 180, h=.62) for d in (-.6, .6)]; table(R, -5.6, 22.4, '#e8904c', 9, 3); table(R, 1.6, 22.8, '#5a6ad0', 13, 3); R.put('Heap3', 11.2, 22.4, 30); R.put('Heap8', -11.4, 22.6, 80)
    corner(R, 6.2, 2.2, 0, '#8a5cf0', 9, couch=False); R.put('PlantTall0', -3.0, 1.9, 0, Pot='#e8904c', Paint='#e8904c', Leaf='#6fc04a'); [R.hang(k, x, z, 6.9, 1.2) for k, x, z in ((1, 0, 5), (1, 3.4, 18.6), (5, -4.8, 12), (4, -9.4, 11.4), (3, 7.1, 8.4), (0, 7.4, 16), (6, -1.4, 14.8))]; [R.float('BubbleW0', x, y, z, k * 60, 'Drift', 1.5, Glow='#fff0a0*1') for k, (x, y, z) in enumerate(((-8.4, 3.2, 10.6), (-10.6, 4.0, 13.2), (-5.4, 3.6, 14.4), (-7.0, 4.6, 7.4), (-2.4, 3.0, 9.4)))]; [R.float('SkyFish%d' % k, x, y, z, a, 'School', .8, Glow='#ffe0a0*1') for k, x, y, z, a in ((0, -2.0, 4.2, 11, 30), (1, 1.6, 5.0, 13.6, 200))]; R.moths(7, seed=41, y=(2.8, 5.4)); R.put('BroomSweep', .6, 9.0, 120, loose=True, name='Sweep'); R.float('Crane', 1.4, 3.8, 6.8, 40, 'Post', 1.1, Paint='#ffd070')
    R.lamp(-8, 4.4, 11.5, '#ffd0a0', 14, 1.4); R.lamp(7, 3.4, 11.5, '#d0a0ff', 11, 1.4); R.lamp(0, 5, 5, '#ffd0a0', 11, 1.0); R.lamp(0, 6.2, 23, '#ffb8e0', 14, 1.3); R.lamp(0, 2.6, 23, '#ffc890', 12, 1.1)


def cafe(L, i=11):
    R = Room(L, i, 'Cafe', 12, Cloth='#fff4ea', Floor='BerryTiles', Floor2='Planks', Side='Beams', Step='Planks', Deck='Planks', Paper='BerryPaper', Ceil='CeilRose', Trim='Beams', Wood='Beams'); C = ('#e87a5a', '#ffd070', '#8fd0a0', '#8fd0ff')
    R.put('CakeCase', -1.7, 15.4, 180, scale=1.1, Paint='#e87a5a', Glass='#fff0c8*0.35', solid=.95); R.put('CakeCase', 1.9, 15.4, 180, scale=1.1, Paint='#e87a5a', Glass='#fff0c8*0.35', solid=.95); R.mark('shop', 0, 15.4, 180, label='The Golden Crumb Bakery', index=3); R.put('Range', 0, 18.5, 180, solid=.9, scale=.92, Paint='#e87a5a', Flame='#ffb050*1'); R.mark('steam', 1.0, 18.3, 0, 1.4, r=.3); [R.put('BreadShelf', q * 4.3, 16.6, -q * 90, scale=.95, solid=1) for q in (-1, 1)]
    for q in (-1, 1):
        for k, z in enumerate((7.2, 12.7)):
            R.put('Booth', q * (half(z) - 2.1), z, -q * 90, scale=1.12, solid=True, Paint=C[(k + (q > 0)) % 4], Glow='#ffd070*1'); [R.mark('seat', q * (half(z) - 2.1 + d), z + e, y, h=.56) for d, e, y in ((1.25, 0, -q * 90), (.75, 1.15, 180 - q * 40), (.75, -1.15, -q * 40))]
        R.put('Divider0', q * 8.6, 9.95, 90, solid=.9, scale=(.7, 1, 1), Paint='#e87a5a', Glow='#ffd070*0.6')
    for k, (x, z) in enumerate(((-3.0, 4.4), (3.0, 4.4), (-5.2, 8.0), (0, 8.2), (5.2, 8.0), (-2.7, 11.6), (2.7, 11.6))):
        R.put('TableSet%d' % (1 if k in (0, 1) else 0), x, z, k * 20, scale=.92, Paint=C[k % 3], Glass='#c8f0ff*0.2'); [R.mark('seat', x + 1.0 * math.sin(a), z + 1.0 * math.cos(a), math.degrees(a) + 180, h=.47) for a in np.radians(k * 20 + np.array((45, 135, 225, 315)))]; R.put('Litter%d' % ((1, 7, 6, 1, 8, 6, 7)[k]), x, z, k * 50, .70, scale=.7, Paint=C[k % 3]) if k > 1 else None; R.mark('mug', x + .3, z - .2, 0, .70)
    for k, (x, z, y) in enumerate(((-9.2, 23.0, 20), (-3.4, 23.4, 10), (3.4, 23.4, -10), (9.2, 23.0, -20))):            # the terrace by the sea
        corner(R, x, z + .9, 180 + y, C[k % 4], k + 10, couch=k % 2 == 0)
    R.sides('w4+b _ _ w0+h9 w3+l B0', 'w1+b _ _ w4+h3 w0+p0 B1', paint='#e87a5a'); table(R, -2.6, 15.6, '#8fd0a0', 6, 2, up=3.7, model='Room/TeaTable', top=.9, r=1.0); table(R, 2.4, 16.8, '#ffd070', 2, 2, up=3.7, model='Room/TeaTable', top=.9, r=1.0); R.put('Room/BookShelf0', -4.0, 18.9, 180, up=3.7, Glow='#ffd070*0.6'); R.put('FloorCushion2', -.2, 14.8, 0, up=3.7, scale=1.2, Paint='#ff9ac8', Cloth='#ffe8c8'); R.put('PlantTall1', 4.0, 14.4, up=3.7, scale=.9, Pot='#e87a5a', Paint='#e87a5a', Leaf='#6fc04a', Glow='#ffd070*1')
    [R.put('Green/PotFlowers%d' % (k % 2), x, z, k * 40, scale=1.3, Petal=('#ff9ac8', '#ffd070')[k % 2], Pot='#e87a5a', Tuft='#8ed05a') for k, (x, z) in enumerate(((-7.2, 2.4), (7.2, 2.4), (-5.8, 13.6), (5.8, 13.6), (-9.4, 17.3), (-4.4, 19.6), (4.4, 19.8), (0, 20.6)))]; [R.float('PourPot', x, y, z, k * 70, 'Pour', 1.3, Paint=C[k % 4]) for k, (x, y, z) in enumerate(((-3.0, 1.9, 9.8), (3.4, 2.1, 6.4), (-.4, 2.5, 12.6), (5.6, 2.2, 10.2), (-8.8, 2.9, 21.6)))]
    [R.hang(k, x, z, 6.9, 1.25) for k, x, z in ((4, -7.5, 3.2), (4, 0, 3.0), (4, 7.5, 3.2), (1, -4.4, 9.6), (1, 4.4, 9.6), (2, 0, 12), (4, -9.8, 19.0), (4, 9.4, 21.4), (1, 0, 22.6))]; R.moths(9, seed=52, y=(2.7, 4.8)); [R.float('Islet2%d' % k, x, 4.4, z, 40, 'Drift', 1.3, Leaf='#6fc04a', Petal='#ff9ac8', Glow='#ffd070*1') for k, x, z in ((1, -8.6, 9.8), (0, 8.8, 9.8))]; R.put('BroomSweep', -5.8, 18.0, 60, loose=True, name='Sweep'); R.float('Crane', 6.4, 4.0, 5.2, 200, 'Post', 1.1, Paint='#8fd0ff'); R.mark('petals', 0, 8, 0, 4.5, r=9)
    R.lamp(0, 5, 6, '#ffcf90', 15, 1.4); R.lamp(0, 2.8, 16.6, '#ffa060', 9, 1.7); [R.lamp(q * 10, 3.2, 10, '#ffd0a0', 9, 1.1) for q in (-1, 1)]; R.lamp(0, 4.6, 23, '#ffe0b0', 15, 1.4)


def inn(L, i=13):
    R = Room(L, i, 'Inn', 8, Floor='InnBoards', Floor2='Rug', Side='Stone', Step='Planks', Deck='Planks', Paper='HushPaper', Ceil='CeilWalnut', Trim='Beams', Wood='Beams'); c = '#8a3a50'
    R.put('Room/GreatHearth', -half(11) + .3, 11, 90, scale=1.0, Stone='Stone', solid=.9); R.mark('hearth', -half(11) + 1.0, 11, 90); [R.put('Room/Couch', x, z, y, scale=1.1, sit=.55, Paint=c, solid=.9) for x, z, y in ((-5.6, 9.6, -90), (-5.6, 12.4, -90), (-7.8, 7.7, 0), (-7.8, 14.3, 180))]; [R.put('Room/ArmChair', x, z, y, sit=.52, Paint=c) for x, z, y in ((-9.8, 7.8, 24), (-9.8, 14.2, 156))]; R.put('Room/TeaTable', -7.9, 10.4, 20, scale=1.1); R.put('Litter1', -7.9, 10.4, 40, .96, scale=.8, Paint='#5a9ad0'); R.put('Room/TeaTable', -7.7, 11.9, 50, scale=1.0); R.put('Litter3', -7.7, 11.9, 0, .88, scale=.8); R.put('Heap2', -9.8, 11.2, 90, scale=.8); R.put('Heap8', -5.6, 14.3, 60, scale=.8); R.put('Room/HearthRug1', -8.6, 11, 0, .012); R.put('Room/FireIrons', -11.2, 14.6, 90)
    R.put('Sight/FrontDesk', 0, 21.4, 180, scale=.86, solid=.9, Metal='Gold', Neon='#ffc060*0.7'); R.far('Sight/KeyRack', 0); R.mark('shop', 3.2, 20.4, 180, label='The Fallen Star Inn', index=5); R.put('Room/TallClock', -5.0, 25.5, 180); R.put('Heap4', 5.0, 20.6, 0, Paint=c); R.put('Sight/LuggageCart', 7.4, 21.0, 40, scale=.95, Paint='#c84a30', solid=.8); [R.put('Room/Trunk', x, z, y, solid=.9) for x, z, y in ((9.8, 24.4, 200), (11.6, 23.2, 250), (10.8, 24.9, 170), (8.2, 24.8, 190))]; R.put('Room/Trunk', 10.3, 24.5, 215, .98); R.put('Heap3', 12.6, 21.0, 60); R.put('Heap7', 6.6, 24.6, 0)
    for k, (x, z) in enumerate(((7.4, 5.8), (10.6, 6.6), (7.6, 9.6), (10.4, 12.6), (7.4, 14.2))):
        table(R, x, z, ('#5a6ad0', '#c84a72', '#3a9a92')[k % 3], (8, 7, 1, 7, 6)[k] + 12 * k, 3 + (k % 2)); R.mark('mug', x + .3, z + .2, 0, .96)
    R.sides('w2+c w1 _ _ N K0', 'w4+h9 w1 q w6+l _ _', paint=c); corner(R, -7.4, 3.0, 20, '#5a6ad0', 1, rug=True); table(R, 0, 13.4, c, 4, 3); R.put('Rug1', 0, 9, 90, .010, scale=(2.6, 1, 1.0), Cloth='Rug'); R.put('PlantTall0', -3.1, 2.0, 0, Pot='#c84a72', Paint=c, Leaf='#6fc04a'); R.put('PlantTall1', 3.4, 2.2, 0, Pot='#c84a72', Paint=c, Leaf='#6fc04a', Glow='#ffd070*1'); R.put('HatStand', -3.0, 17.0, 0, Paint='#c84a72', Cloth='#ffd070'); corner(R, -10.0, 23.6, 150, '#c84a30', 13, couch=False)
    R.put('Sight/Piano', 7.6, 25.0, 180, up=3.9, solid=.9); R.put('Room/Stool', 7.6, 23.4, 0, up=3.9, sit=.6); R.put('CelloPair', 11.0, 24.8, 180, up=3.9, solid=.6); corner(R, 11.0, 20.4, -60, c, 2, 3.9, couch=False); R.put('Room/BookShelf0', half(23) - .4, 22.6, -90, up=3.9, Glow='#ffd070*0.6'); table(R, 7.4, 20.6, '#3a9a92', 3, 2, up=3.9); R.float('NoteRibbon', 7.4, 6.2, 22.4, 20, 'Drift', .9, Glow='#ffe080*1')
    R.put('Room/Chandelier', 0, 10, 0, 6.2, scale=1.1, Crystal='#ffe8c0*0.8'); [R.hang(k, x, z, 6.9, 1.1) for k, x, z in ((1, 7.6, 8), (1, 9.4, 14), (2, 0, 16.4), (0, -7.6, 18.4), (6, 0, 5))]; R.moths(8, seed=61, y=(2.8, 4.8)); R.put('BroomSweep', 2.6, 16.8, 100, loose=True, name='Sweep'); R.put('KnitAir', -5.4, 10.95, 60, loose=True, name='Knit', Cloth='#c84a72'); [R.float('PourPot', x, y, z, k * 90, 'Pour', 1.2, Paint=('#5a9ad0', '#ffd070')[k % 2]) for k, (x, y, z) in enumerate(((9.0, 2.4, 9.4), (-7.0, 1.0, 9.0)))]; R.float('CandleRing', -7.6, 4.0, 11, 0, 'Drift', 1.3, Glow='#ffb060*1'); R.float('Crane', 2.4, 4.4, 18.6, 100, 'Post', 1.1, Paint='#ffffff'); R.float('Crane', -2.0, 5.0, 14.6, 220, 'Post', 1.1, Paint='#ff9ac8')
    R.lamp(-9.4, 1.6, 11, '#ff9a50', 12, 1.9); R.lamp(0, 5, 8, '#ffd0a0', 14, 1.2); R.lamp(9, 3.6, 10, '#ffc890', 11, 1.2); R.lamp(0, 3.6, 22, '#ffd090', 11, 1.3); R.lamp(9.6, 6.2, 22, '#ffd8a0', 10, 1.2)


def music(L, i=17):
    R = Room(L, i, 'Music', 3, Floor='StaveFloor', Floor2='LightFloor', Side='Beams', Step='Planks', Deck='Planks', Paper='HarpPaper', Ceil='PleatSky', Trim='Gold', Wood='Beams'); c = '#8a5cf0'
    with R.here():
        L.mark('dance', (0, -.4, 10.2), 0, r=5.4); L.mark('dais', (0, 0, 21.6), 0, w=18, d=6.2, h=.8)
    R.put('Sight/Piano', -6.0, 18.4, 150, solid=.9); R.put('Room/Stool', -5.2, 17.0, -30, sit=.6); R.put('CelloPair', 5.0, 17.8, 195, solid=.6); R.put('Harp', 8.4, 17.6, 220, solid=.6, Glow='#ffe080*1'); R.put('DrumKit', 0, 24.6, 180, solid=.8, Paint='#c84a72'); R.put('Sight/ReedOrgan', -9.6, 22.8, 140, scale=1.4, solid=.9); [R.put('Drum', x, z, k * 40, Paint='#5a6ad0') for k, (x, z) in enumerate(((5.0, 23.6), (6.2, 22.6), (7.3, 21.4)))]; R.put('Chimes', -3.4, 21.2, 170, solid=.7); R.mark('chimes', -3.4, 21.2, 170); R.put('CelloPair', 9.8, 21.4, 230, solid=.6); [R.put('Room/SideChair', x, z, y, sit=.5, Paint=c) for x, z, y in ((3.0, 18.6, 190), (-3.0, 18.6, 170), (3.4, 21.4, 195), (-8.2, 20.4, 150), (7.2, 19.6, 215))]; R.put('Lectern2', 0, 15.6, 0, Paint=c)
    for q in (-1, 1):
        for k, z in enumerate((5.0, 9.9)):
            R.put('Room/Couch', q * (half(z) - 1.5), z, -q * 90, scale=1.15, sit=.55, Paint=(c, '#c84a72')[k], solid=.9); R.put('SideTab', q * (half(z) - 1.4), z + 1.6, k * 40, Paint=c, Glow='#ffc0ff*1'); R.put('FloorCushion%d' % k, q * 9.7, z + .3, q * 40, scale=1.2, Paint=('#ff9ac8', '#8fd0ff')[k], Cloth='#ffe8f0')
        R.put('LampTall', q * 12.0, 2.6, Cloth='#e0c0ff', Glow='#e0a0ff*1'); R.put('PlantTall%d' % (q > 0), q * 3.4, 2.1, q * 40, Pot='#8a5cf0', Paint=c, Leaf='#6fc04a', Glow='#ffd070*1'); R.put('Heap%d' % (0 if q < 0 else 8), q * 5.6, 2.4, q * 60, Paint=c)
    R.sides('w1 S w9 w6+h7 B0 _', 'w0 S w1 w3+t B1 _', glow='#e0a0ff*0.8', paint=c); R.far('Swag', -5.6, up=1.2, scale=(.9, .84, 1), off=.2, Cloth='#c84a72'); R.far('Swag', 5.6, up=1.2, scale=(.9, .84, 1), off=.2, Cloth='#c84a72')
    R.float('DiscoStar', 0, 5.6, 10.2, 0, 'Spin', 1.5, Crystal='#ff9ae8*0.8'); [R.float('NoteRibbon', x, y, z, a, 'Drift', s, Glow=g) for x, y, z, a, s, g in ((-4.6, 3.6, 13.4, 30, 1.0, '#ffe080*1'), (4.8, 4.2, 14.2, -30, 1.1, '#8fe0ff*1'), (0, 4.8, 19.6, 0, 1.2, '#ff9ae0*1'))]; R.float('RuneRing1', 0, -.37, 10.2, 0, 'Spin', 4.9, Glow='#ff9ae8*0.8'); R.moths(8, seed=70, glow='#ffb0ff*1', y=(3.0, 4.6)); [R.float('BubbleW%d' % (k % 3), x, y, z, 0, 'Drift', 1.4, Glow='#fff0a0*1') for k, (x, y, z) in enumerate(((-8, 3.2, 8), (8, 3.6, 7), (6.6, 4.4, 12.6)))]
    R.lamp(0, 5.0, 10.2, '#ff9ad8', 14, 1.5); R.lamp(0, 4.2, 20.4, '#ffd090', 13, 1.5); [R.lamp(q * 10.4, 2.6, 7.4, '#c890ff', 9, 1.2) for q in (-1, 1)]; R.mark('lampswitch', 3.4, 1.2, 0, 1.4, group='Music')


def library(L):
    g = dict(Glow='#ffd070*0.7'); W1, W2 = '#c84a72', '#3a9a92'
    for i, name in ((23, 'LibraryA'), (22, 'LibraryB')):
        R = Room(L, i, name, 4, Floor='ReadFloor' if i == 23 else 'BookCarpet', Floor2='Rug' if i == 23 else 'Planks', Side='Beams', Step='Planks', Deck='Planks', Paper='QuillPaper' if i == 23 else 'MapPaper', Ceil='CeilWood', Trim='Beams', Wood='Beams')
        for q in (-1, 1):                                                   # shelves to the ceiling, both floors
            for k, z in enumerate((7.0, 12.4, 17.8)):
                R.wallside('Bookwall%d' % ((k + (q > 0)) % 2), q, z, up=R.y(q * (half(z) - .6), z), off=.4, solid=.95, Paint=(W1, W2)[k % 2]); R.wallside('Room/BookcaseBig%d' % (k % 2), q, z, up=7.5, off=.4, solid=.95, **g)
        for k, x in enumerate((-10.3, -5.1, 5.1, 10.3)):
            R.far('Bookwall%d' % ((k + i) % 2), x, scale=(1, .98, 1), off=.18, solid=.95, Paint=(W1, W2)[i % 2]); R.far('Room/BookcaseBig%d' % (k % 2), x, up=7.5, off=.18, **g)
        R.far('Room/TallClock', 0, scale=1.3, off=.2); [R.put('Room/LibraryLadder', q * (half(z) - 1.3), z, -q * 90, scale=1.1) for q, z in ((-1, 9.6), (1, 15.0))]
        for q in (-1, 1):                                                   # and the walk between them
            [R.put('Room/ArmChair', q * (half(z) - 2.4), z, -q * 90 + 20, up=7.5, sit=.52, Paint=(W1, W2)[q > 0]) for z in (9.6, 15.0)]; R.put('SideTab', q * (half(10.4) - 2.3), 10.7, 30, up=7.5, Paint=W2, Glow='#ffd070*1'); R.put('Heap1', q * (half(16) - 2.4), 16.4, q * 50, up=7.5, **g); R.put('LampTall', q * (half(5) - 1.0), 4.4, up=7.5, Cloth='#ffe0b0', Glow='#ffd070*1'); R.put('GlobeBig', q * 5.2, 1.9, 0, up=7.5, scale=.75, solid=.7); R.put('Divider0', q * 2.2, 24.3, 0, up=7.5, scale=(.7, 1, .8), Paint=W1, **g)
        R.float('Room/Chandelier', 0, 11.6, 12, 0, '', 2.0, Crystal='#ffe8c0*0.8'); [R.float('BookFlock', x, y, z, a, 'Flock', s) for x, y, z, a, s in ((-3, 9.8, 8, 70, 1.1), (3.6, 11.0, 15, 250, 1.2), (0, 6.6, 12, 160, 1.0))]; [R.float('Room/Tome', 6.5 * math.sin(a), 5.4 + 1.8 * math.sin(2 * a), 12.6 + 6.5 * math.cos(a), k * 40, 'FloatingBook', 1.0, Paint=('#4a6ae0', W1, W2, '#ffb050')[k % 4]) for k, a in enumerate(np.linspace(0, math.tau, 15)[:-1])]; R.moths(7, seed=80 + i, y=(3, 10)); R.lamp(0, 9.8, 12, '#ffd8a0', 18, 1.6); R.lamp(0, 3.4, 20, '#ffc890', 12, 1.3); R.lamp(0, 3.0, 7, '#ffd8a0', 11, 1.3)
        if i == 23:
            R.put('RoundDesk', 0, 18.0, 180, solid=True, Glow='#ffe0a0*1', Paint=W2); R.mark('npc', 0, 18.2, 180, key='Wren'); R.mark('point', 4.6, 20.8, 200, key='SpellTome'); R.float('QuillAir', 1.7, 2.7, 17.2, 200, 'Write', 1.0, Glow='#ffe080*1'); R.float('RuneRing1', 0, .64, 18.0, 0, 'Spin', 1.2, Glow='#ffd070*0.8')
            for k, a in enumerate(np.linspace(0, 360, 8)[:-1]):
                x, z = 2.9 * math.sin(math.radians(a)), 7.6 + 2.9 * math.cos(math.radians(a)); (R.put('Room/ArmChair', x, z, a + 180, sit=.52, Paint=(W1, W2)[k % 2]) if k % 2 == 0 else R.put('FloorCushion%d' % (k % 3), x, z, a, scale=1.3, Paint='#ffb050', Cloth='#ffe8c8'))
            table(R, 0, 7.6, W1, 2, 0, model='Room/TeaTable', top=.9); [R.put('BookTower%d' % (q > 0), q * 5.7, 11.0, q * 40, solid=.6, Glow='#ffd070*1') for q in (-1, 1)]; [R.put('Divider0', q * 6.4, 3.4, q * 24, solid=.9, Paint=W1, **g) for q in (-1, 1)]; [table(R, q * 10.6, 9.7, W2, 4 + k, 2) for k, q in enumerate((-1, 1))]; [table(R, q * 11.0, 15.1, W1, 6 + k, 2) for k, q in enumerate((-1, 1))]; [R.put('Heap%d' % h, x, z, a, **g) for h, x, z, a in ((1, -3.0, 13.0, 0), (7, 3.4, 13.2, 50), (5, -4.4, 21.8, 0), (0, 5.2, 14.8, 40), (1, -8.0, 21.6, 90))]; [R.put('PlantTall%d' % (q > 0), q * 3.3, 1.9, 0, Pot=W2, Paint=W2, Leaf='#6fc04a', Glow='#ffd070*1') for q in (-1, 1)]; R.put('Room/OwlPerch', 3.0, 21.4, 200); R.put('Room/OwlBody', 3.0, 21.4, 200, 1.62); R.put('Room/OwlHead', 3.0, 21.4, 190, 2.1); R.wallside('WallBit1', -1, 2.99, 2.4, .0); R.wallside('WallBit3', 1, 2.99, 2.4, .0, Glow='#ffd070*0.8', Crystal='#8fe0ff*0.6')
        else:
            R.mark('point', 5.8, 18.6, 200, key='OldRoster'); [R.put('BookTower%d' % (k % 2), x, z, k * 70, solid=.6, Glow='#ffd070*1') for k, (x, z) in enumerate(((0, 15.6), (-1.0, 6.4), (1.0, 20.8)))]
            for k, (x, z) in enumerate(((-6.6, 7.2), (-4.2, 16.2), (-7.0, 17.6), (4.2, 8.2), (6.8, 8.4), (4.4, 15.8))):
                R.put('Room/BookShelf%d' % (k % 2), x, z, 90, scale=1.05, solid=.9, **g); R.put('Room/BookShelf%d' % ((k + 1) % 2), x, z, -90, scale=1.05, solid=.9, **g)
            table(R, -5.2, 11.4, W1, 2, 3); table(R, 5.6, 11.6, W2, 4, 3); table(R, 7.0, 18.4, W1, 0, 2); table(R, -5.6, 19.0, W2, 11, 2); corner(R, -7.6, 2.6, 20, W2, 6, couch=False); corner(R, 9.6, 2.6, -20, W1, 7, couch=False); None
            corner(R, -5.6, 10.6, 0, W1, 12, 3.6, couch=False); corner(R, 1.0, 10.6, 0, W2, 5, 3.6, couch=False); R.put('Room/BookShelf0', 5.4, 10.0, 0, up=3.6, **g); R.put('Heap1', 7.0, 10.6, 20, up=3.6, **g); [R.put('Heap%d' % h, x, z, a, **g) for h, x, z, a in ((1, 1.6, 9.0, 0), (7, -1.2, 18.4, 50), (1, 8.4, 7.2, 0), (5, -8.0, 14.4, 0), (0, 3.8, 19.8, 60))]; R.put('StarDoor', -1.4, 21.6, 160, solid=.8, Paint='#5a6ad0', Glow='#ffe080*1'); R.float('RuneRing0', 1.0, 4.6, 12.6, 0, 'Spin', 1.6, Glow='#ffd070*0.8')




# ------------------------------------------------------------------ and then no bare floor (fill.py finds where)
GOLD = '#ffd070*0.8'


def _things(R, c, theme):
    """What a room of this sort has lying about, by how much space there is for it: metres -> [put(x, z, up, k), ...]."""
    toward = lambda x, z: math.degrees(math.atan2(-x, 12.5 - z)); c2 = {'study': '#3a9a92', 'cafe': '#ffd070', 'inn': '#5a6ad0', 'play': '#3a9a50', 'shop': '#ffb050', 'music': '#c84a72', 'bed': '#ffd070', 'art': '#8fd0a0', 'bar': '#c84a72', 'hall': '#c84a72', 'crypt': '#8a7ac8', 'green': '#ffd070', 'cold': '#c84a72', 'forge': '#ffb050', 'sky': '#ffb050'}.get(theme, '#ffd070')
    col = lambda k: c if k % 2 else c2; g = dict(Glow=GOLD); lit = lambda k: {'study': (0, 2, 4, 11, 2, 0), 'cafe': (1, 7, 8, 6, 1, 7), 'inn': (8, 3, 1, 7, 10, 3), 'play': (3, 9, 8, 3, 7, 9), 'shop': (5, 4, 6, 11, 3, 10), 'music': (0, 1, 6, 8, 11, 3), 'bed': (10, 1, 6, 9, 2, 8), 'art': (0, 6, 1, 4, 8, 6), 'bar': (3, 8, 7, 1, 11, 3)}.get(theme, (2, 5, 0, 11, 4, 1))[k % 6]
    hp = lambda k: {'study': (1, 7, 5, 1, 0, 4), 'cafe': (3, 9, 8, 4, 2, 3), 'inn': (4, 8, 3, 0, 2, 9), 'play': (6, 3, 9, 2, 0, 5), 'shop': (3, 9, 7, 4, 3, 0), 'music': (0, 8, 2, 4, 5, 3), 'bed': (2, 8, 6, 3, 1, 0), 'art': (7, 5, 9, 1, 7, 0), 'bar': (9, 4, 2, 8, 3, 0), 'green': (9, 4, 0, 7, 8, 1), 'forge': (9, 1, 5, 7, 0, 4)}.get(theme, (0, 1, 7, 5, 4, 3))[k % 6]

    def talk(x, z, up, k):
        corner(R, x - .5 * math.sin(math.radians(toward(x, z))), z - .5 * math.cos(math.radians(toward(x, z))), toward(x, z), col(k), k * 7 + 3, up, couch=True); return 2.5

    def tab(x, z, up, k):
        table(R, x, z, col(k), lit(k) + 12 * k, 3 + k % 2, up=up, r=1.12); return 1.75

    def pair(x, z, up, k):
        a = toward(x, z); s, t = math.sin(math.radians(a)), math.cos(math.radians(a)); R.put('Room/ArmChair', x - .62 * t, z + .62 * s, a + 14, up=up, sit=.52, Paint=col(k)); R.put('SideTab', x + .55 * t, z - .55 * s, k * 40, up=up, Paint=col(k + 1), Glow='#ffd070*1'); R.put('Rug0', x, z, k * 30, .010, up, .55, Paint=col(k + 1)); return 1.2

    def nest(x, z, up, k):
        for j in range(3):
            p = pt(.62, j * 120 + k * 40); R.put('FloorCushion%d' % ((j + k) % 3), x + p[0], z + p[2], j * 120 + k * 40, up=up, scale=1.05, Paint=(c, c2, '#8fd0ff')[j], Cloth='#ffe8c8'); (j == 0) and R.mark('seat', x + p[0], z + p[2], j * 120 + k * 40 + 180, up=up, h=.26)
        R.put('Litter%d' % lit(k), x, z, k * 50, .02, up, .9, Paint=col(k), Glow=GOLD); return 1.15

    def tree(x, z, up, k):
        R.put('PlantTall%d' % (k % 2), x, z, k * 50, up=up, scale=1.0 + .1 * (k % 3), solid=.4, Pot=col(k), Paint=col(k), Leaf='#6fc04a', Glow=GOLD); p = pt(.75, k * 80); R.put('Heap%d' % hp(k + 1), x + p[0], z + p[2], k * 60, up=up, scale=.75, Paint=col(k), Glow=GOLD) if k % 2 else R.put('Green/PotFlowers%d' % (k % 2), x + p[0] * .7, z + p[2] * .7, k * 30, up=up, scale=1.05, Petal='#ff9ac8', Pot=col(k + 1), Tuft='#8ed05a'); return 1.0

    def trunk(x, z, up, k):
        a = toward(x, z) + 20; R.put('Room/Trunk', x, z, a, up=up, solid=.9); R.put('Litter%d' % lit(k), x, z, a, .97, up, .8, Paint=col(k), Glow=GOLD); return .95

    def case(x, z, up, k):
        R.put('Divider%d' % (0 if k % 3 else 1), x, z, toward(x, z) + 90 * (k % 2), up=up, solid=.9, Paint=col(k), Glow=GOLD); return 1.2

    def heap(x, z, up, k):
        R.put('Heap%d' % hp(k), x, z, k * 67, up=up, Paint=col(k), Glow=GOLD, scale=.95); return .7

    def one(m, r, s=1.0, **kw):
        return lambda x, z, up, k: (R.put(m, x, z, k * 53, up=up, scale=s, **{**dict(Paint=col(k), Glow=GOLD), **kw}), r)[1]
    lamp, books, cand, urn, scroll, stool = one('LampTall', .4, Cloth='#ffe0b0', Glow='#ffd070*1'), one('Room/BookPile0', .45), one('Street/Candles0', .4, 1.1, Flame='#ffb050*1'), one('Room/FernUrn', .75, .85, Leaf='#5cb85c'), one('Room/ScrollBasket', .35, 1.1), one('Room/Stool', .3)
    T = {2.6: [talk], 1.9: [tab, tab, talk], 1.3: [pair, nest, tree, trunk, case, pair, nest], .8: [heap, tree, heap, urn, heap], .5: [lamp, books, scroll, cand]}
    T[1.9] = [tab]
    if theme == 'study':
        T[1.3] = [pair, case, one('GlobeBig', .9, .85), trunk, nest, pair, one('BookTower0', .6), tree]
    elif theme == 'art':
        T[1.3] = [lambda x, z, up, k: (R.put('EaselPic%d' % (k % 4), x, z, toward(x, z), up=up, solid=.6), R.put('Room/Stool', x + .95 * math.sin(math.radians(toward(x, z))), z + .95 * math.cos(math.radians(toward(x, z))), 0, up=up, sit=.6), 1.1)[2], nest, trunk, one('PotWheel', 1.0), tree, case]
    elif theme == 'forge':
        T[1.3] = [trunk, one('Cauldron', .75, .85, Glow='#ff9a40*1'), nest, one('Street/Brazier', .5, 1.1, Flame='#ffa040*1'), pair]; T[.8] = [heap, one('Street/CoalHeap1', .7, .7), heap, one('Street/Barrel', .5), one('Room/FireIrons', .4)]
    elif theme == 'cold':
        T[1.3] = [nest, one('SnowFolk0', .6, .8), pair, one('Castle/Crystal1', .7, 1.0, Crystal='#9adcff*0.4'), trunk]; T[.8] = [heap, one('Room/SnowDrift', .7, .6), one('Castle/Crystal0', .5, .8, Crystal='#9adcff*0.4'), heap]
    elif theme == 'green':
        T[1.3] = [tree, one('Castle/FlowerBed0', 1.1, .85, Leaf='#5cb85c', Petal='#ff9ac8', Tuft='#8ed05a'), nest, one('Castle/FlowerBed1', 1.1, .85, Leaf='#5cb85c', Petal='#ffd070', Tuft='#8ed05a')]; T[.8] = [one('Green/BushBloom0', .6, .8, Leaf='#6fc04a', Petal='#ffd070'), one('DancePlant0', .4, 1.0, Leaf='#6fc04a', Petal='#ff9ac8', Pot='#d88a5c'), one('Green/Flowers1', .6, 1.0, Petal='#c9a0ff', Tuft='#8ed05a', Leaf='#6fc04a'), heap, one('Green/Shrooms0', .5, 1.2, Cap='#e8604c')]; T[.5] = [one('Green/Tuft1', .4, 1.2, Tuft='#8ed05a', Leaf='#6fc04a'), one('GlowCaps0', .4, 1.0, Glow='#a8ffb0*0.9')]
    elif theme == 'crypt':
        T[1.3] = [one('CandleBank', .85, .9, Flame='#a0ffc0*1'), trunk, nest, one('Room/Bust', .4, 1.1), pair]; T[.8] = [one('Street/Candles1', .45, 1.4, Flame='#a0ffc0*1'), heap, one('GlowCaps1', .6, 1.2, Glow='#a0ffd0*0.9'), heap]
    elif theme == 'shop':
        T[1.3] = [trunk, tree, one('Cauldron', .75, .8, Glow='#a0e0ff*1'), one('HatStand', .7, 1.0, Cloth='#ffd070'), nest, one('PetPerch0', .6, 1.0)]; T[.8] = [heap, one('Street/Basket1', .45, 1.2, Pot='#e8a04c'), one('Street/Sacks0', .6), heap, one('Street/Crate0', .55), one('Street/Basket3', .45, 1.2, Pot='#e8a04c'), one('Street/Barrel', .45)]
    elif theme == 'bar':
        T[1.3] = [pair, one('Shaker', .5, 1.6, Glow='#ff9ae0*1'), tree, nest, pair]
    return T


# what stands out in the middle of a room's floor, that no other room has: (model, how far it reaches)
ISLES = dict(Sleepover=(('StoryTent', 1.5), ('MoonCradle', 1.6), ('MidnightFeast', 1.55)), MarketB=(('CardCastle', 1.3), ('KittenTower', 1.15)), Den=(('StumpHouse', 1.6), ('MoleMounds', 1.3)), ClassDeath=(('BoneHound', 1.4), ('GhostChoir', 1.1)), ClassFire=(('EmberNest', 1.0),), LibraryB=(('IndexTree', 1.2),),
             LibraryA=(('ReadingBoat', 1.6),), MarketA=(('SnailWagon', 1.65),), ClassLife=(('PumpkinCottage', 1.5),), ClassBalance=(('EvenPlank', 1.7),), Music=(('MouseBand', 1.45),), Studio=(('GreatCanvas', 1.6), ('HalfDragon', 1.4)))
YIELDS = {'heap': 1, 'bit': 1, 'basket': 1, 'plant': 1, 'pot': 1, 'cushion': 1, 'side': 1.4, 'chest': 1.4, 'screen': 2, 'globe': 2, 'coats': 1.4, 'pan': 2, 'easel': 1.4, 'perch': 2, 'scope': 1.4, 'log': 1.4, 'stool': 1.4, 'chair': 1.4, 'arm': 2.4, 'table': 3.4, 'low': 3.4, 'sofa': 4.5, 'lamp': 1.6, 'crystal': 1.4, 'caps': .6, 'bloom': .6, 'grass': .5, 'ring_': 1, 'topiary': 1.4, 'rug': 0}          # (who makes room, and how much of a shame it is)


def _isles(R, y, ways):
    """A room's own great things, each where there's most room for it; whatever small stuff's in the way goes somewhere else, or goes."""
    from fill import Space
    L, out = R.L, []
    for model, r in ISLES.get(R.name, ()):
        with R.here():
            S = Space(L, y, (-15.2, .9), (15.2, 26), wall=lambda x, z: min(W(z) - .1 - abs(x), 25.9 - z, z - .9), step=.3); m, o = L._at[-1]; S.O = []; K = []
            for q in L.items:
                if q['k'] == 'm' and q['group'] == R.name:
                    n = len(S.O); S.take(q, (q['pos'] - o) @ m, m); len(S.O) > n and K.append((q, S.O[-1]))
        for a, b, w, h0, h1 in R.F.ramps:
            d = (b - a) / np.linalg.norm(b - a); S.way([a - d * 1.0, b + d * 1.0], w / 2 + .1)
        S.way([(0, -1), (0, 5.0)], 1.5); [S.way(*q) if isinstance(q[0][0], (tuple, list)) else S.way(q) for q in ways]
        room = np.array([min(S.clear(x, z) + .15, S.wall(x, z)) for x, z in S.P]); cost = np.zeros(len(S.P)); far = np.full(len(S.P), 9.0)
        for q, k in K:
            d = S.far(k); v = YIELDS.get(q.get('kind')) if q.get('hall') else None
            if v is None:
                far = np.minimum(far, d)
            else:
                cost += np.where(d < r + .30, v, 0)
        good = np.array([room[i] > r + .10 and far[i] > r + .45 for i in range(len(S.P))]); order = sorted(np.flatnonzero(good), key=lambda i: cost[i] - .8 * min(far[i], r + 1.6)); i = next((i for i in order[:900] if S.level(*S.P[i], r * .92)), None)
        if i is None:
            L.lost[('no room for', model)] += 1; out.append('%s: no room' % model); continue
        x, z = S.P[i]; gone = [q for q, k in K if q.get('hall') and q.get('kind') in YIELDS and q.get('kind') != 'rug' and S.far(k)[i] < r + .30]; T = [q for q in gone if q['kind'] in ('table', 'low')]
        gone += [q for q, k in K if q.get('hall') and q.get('kind') in ('chair', 'arm', 'stool', 'cushion') and all(q is not g for g in gone) and any(math.hypot(*(q['pos'] - t['pos'])[[0, 2]]) < 1.9 for t in T)]
        for q in gone:
            L.drop(q, 'made room')
        with R.here():
            L.own('Hall/' + model, (x, R.F.y(x, z), z), math.degrees(math.atan2(-x, 12.5 - z)) if abs(x) + abs(z - 12.5) > 1 else 180, 1.0, None, 'isle')
        out.append('%s (%.1f, %.1f) for %d' % (model, x, z, len(gone)))
    return out


def _fill(R, theme, c=None, gap=1.45, ways=(), up=None, poly=None, most=40, seed=0):
    """Fills what's bare of the floor, or of a loft (up: its height, poly: its outline)."""
    from fill import Space
    if poly is None and R.name in ISLES:
        R.L.isles[R.name] = _isles(R, lambda x, z: R.F.y(x, z) if abs(x) < W(z) and .95 < z < 25.9 else None, ways)
    with R.here():
        y = (lambda x, z: R.F.y(x, z) if abs(x) < W(z) and .95 < z < 25.9 else None) if poly is None else (lambda x, z: up if inside(poly, x, z) else None); S = Space(R.L, y, (-15.2, .9), (15.2, 26), wall=lambda x, z: min(W(z) - .1 - abs(x), 25.9 - z, z - .9))
    for a, b, w, h0, h1 in R.F.ramps:
        d = (b - a) / np.linalg.norm(b - a); S.way([a - d * 1.0, b + d * 1.0], w / 2 + .1)
    if poly is None:
        S.way([(0, -1), (0, 5.0)], 1.5)
    for q in ways:
        S.way(*q) if isinstance(q[0][0], (tuple, list)) else S.way(q)
    T = _things(R, c or R.c, theme); c0 = {k: seed for k in T}

    def put(x, z, want, k):
        L_ = T[want]; r = L_[c0[want] % len(L_)](x, z, up, k + seed); c0[want] += 1; return r
    n = S.run(put, gap, most, seed); return n


Room.things, Room.fill = _things, _fill


LOFTS = {}          # the lofts, taken from the floors: name -> [(height, outline)]
for _n, _f in FLOORS.items():
    LOFTS[_n] = [(y, poly) for y, poly, th, top, *_ in _f.D if top == 'tdeck' and th > .2]


def bare(L):
    """The last pass: whatever floor is still bare gets something on it. (Not the theatre's: nothing goes between a seat and its screen.)"""
    say = {}
    for name, i, theme, c, ways in (('ClassFire', 2, 'forge', '#e8542c', [([(0, 5), (0, 22)], 1.2)]), ('ClassIce', 4, 'cold', '#7cc8f0', [([(0, 5), (0, 9)], 1.0), ([(0, 14.6)], 6.0), ([(2.6, 13.6), (8, 9)], .9)]), ('ClassStorm', 5, 'sky', '#8a5ce0', [([(0, 5), (0, 9)], 1.0), ([(0, 13.2)], 3.7)]), ('ClassLife', 8, 'green', '#5cb85c', [([(0, 0), (.3, 5), (-.9, 11), (-.4, 18.6), (0, 21)], 1.2)]), ('ClassDeath', 20, 'crypt', '#5a8a78', [([(0, 5), (0, 21.8)], 1.6)]), ('ClassMyth', 19, 'music', '#e8c040', [([(0, 5), (0, 18)], 1.2)]), ('ClassBalance', 16, 'study', '#d0905a', [([(0, 5), (0, 21)], 1.3)]),
                                      ('Mirrors', 0, 'hall', '#8a5cf0', [([(0, 11.2)], 5.6), ([(0, 5), (0, 22)], 1.4), ([(0, 22.8)], 2.6), ([(0, 3)], 1.0)]), ('Observatory', 1, 'study', '#5a6ad0', [([(0, 6.4)], 3.4), ([(0, 5), (0, 12)], 1.1)]), ('Games', 7, 'play', '#c84a30', [([(0, 5), (0, 17.6)], 1.2), ([(-8.4, 25), (-8.4, 22.4)], .9)]), ('MarketA', 10, 'shop', '#c84a72', [([(0, 5), (0, 20)], 1.2), ([(-8, 10.4), (8, 10.4)], .9)]), ('MarketB', 14, 'shop', '#e8904c', [([(0, 5), (0, 20.4)], 1.2)]), ('Cafe', 11, 'cafe', '#e87a5a', [([(0, 5), (0, 14.2)], 1.1), ([(-6.6, 14), (6.6, 14)], .9)]), ('Inn', 13, 'inn', '#8a3a50', [([(0, 5), (0, 20)], 1.3)]), ('Music', 17, 'music', '#8a5cf0', [([(0, 10.2)], 5.6), ([(0, 5), (0, 24)], 1.1)]), ('LibraryA', 23, 'study', '#c84a72', [([(0, 5), (0, 14)], 1.1), ([(0, 18)], 3.4)]), ('LibraryB', 22, 'study', '#3a9a92', [([(0, 5), (0, 22)], 1.1)])):
        R = Room.__new__(Room); R.L, R.i, R.base, R.F, R.name, R.w, R.c = L, i, HALL, FLOORS[name], name, W, c; L.group = name; say[name] = [R.fill(theme, c, ways=ways, seed=i)]
        for k, (y, poly) in enumerate(LOFTS[name]):
            say[name].append(R.fill(theme if theme not in ('green', 'cold', 'forge') else 'study', c, up=y, poly=poly, seed=i + 3 + k))
    return say


def ground_rooms(L):
    mirrors(L); observatory(L); theatre(L); games(L); market_a(L); market_b(L); cafe(L); inn(L); music(L); library(L)


# ------------------------------------------------------------------ upstairs
def welcome(L, i=0):
    """The first room anybody goes into: under the keep, behind the balcony they arrive on. The foot of the Headmaster's Tower stands in it."""
    R = Room(L, i, 'Welcome', 3, up=True, Floor='MosaicW', Floor2='StarFloor', Side='Trim', Step='Planks', Deck='Planks', Paper='CrestPaper', Ceil='DawnSky', Trim='Gold', Wood='Beams'); R.c = c = '#5a6ad0'
    R.float('MiniCastle', 0, 1.75, 10.8, 0, 'Spin', 1.7, Petal='#ff9ac8', Glow='#ffe080*1'); R.float('RuneRing0', 0, .54, 10.8, 0, 'Spin', 2.2, Glow='#8fc0ff*1'); R.float('RuneRing2', 0, 3.7, 10.8, 0, 'Spin', 1.7, Glow='#ffe080*0.9'); R.mark('sparks', 0, 10.8, 0, .6, r=2.2, colour='#a0c8ff')
    with R.here():
        L.put('Starfall/KeepFoot', (0, 0, 0), solid=True, Paint=c, Glow=GOLD, Paper='Stars'); [L.mark('seat', (3.05 * math.sin(a), 0, .9 + 3.05 * math.cos(a)), math.degrees(a), h=.52) for a in np.radians((-68, -40, 40, 68))]
    R.mark('board', 0, 3.84, 0, 1.95, what='clock', w=1.7, h=1.3)
    for x, k, y in ((-9.6, 'rules', 50), (-5.0, 'dorms', 22), (5.0, 'players', -22), (9.6, 'credits', -50)):
        z = 22.0 if abs(x) > 8 else 24.6; R.put('BoardBig', x, z, 180 - y, 2.6, scale=1.12); R.mark('board', x, z, 180 - y, 2.6, what=k)
    R.put('BoardBig', 0, 25.3, 180, 3.0, scale=(1.1, 1.1, 1)); R.mark('board', 0, 25.2, 180, 3.0, what='guide'); R.put('Lectern2', 0, 20.8, 180, scale=1.2, Paint=c, solid=.8); R.float('QuillAir', 1.4, 2.3, 20.4, 200, 'Write', 1.0, Glow='#8fe0ff*1')
    with R.here():
        for q in (-1, 1):
            x = q * (half(11) - .5); L.put('Starfall/MirrorBig1', (x, 2.65, 11), -q * 90, 1.1); L.mark('mirror', (x - q * .05, 2.65, 11), q * 90, w=2.64, h=3.74, group='Welcome%d' % (q > 0))
    for q in (-1, 1):
        corner(R, q * 11.0, 5.6, -q * 90, (c, '#c84a72')[q > 0], 3 + (q > 0)); corner(R, q * 11.6, 15.6, -q * 90, ('#3a9a92', '#ffb050')[q > 0], 8 + (q > 0)); R.put('PlantTall%d' % (q > 0), q * 3.9, 1.5, 0, Pot='#ffd070', Paint=c, Leaf='#6fc04a', Glow=GOLD); R.put('PlantTall%d' % (q < 0), q * 7.2, 24.8, 0, Pot='#ffd070', Paint=c, Leaf='#6fc04a', Glow=GOLD); R.put('Room/Couch', q * 5.0, 10.8, -q * 90, sit=.55, scale=1.1, Paint=(c, '#c84a72')[q > 0], solid=.9)
    R.sides('w2+h0 _ _ w1 S P', 'w0+t _ _ w6 S K0', glow=GOLD, paint=c); R.put('Room/Trunk', 5.0, 4.6, 200, solid=.9); R.put('Heap4', 5.4, 3.4, 0, Paint=c); R.put('Heap3', -5.0, 4.6, 40); R.put('Sight/LuggageCart', -5.4, 15.8, 30, solid=.7, Paint='#c84a30'); R.put('Room/OwlPerch', 3.8, 22.2, 200); R.put('Room/OwlBody', 3.8, 22.2, 200, 1.62); R.put('Room/OwlHead', 3.8, 22.2, 190, 2.1); R.put('GlobeBig', -3.6, 22.2, 0, scale=.85, solid=.7)
    [R.float('Crane', x, y, z, a, 'Post', 1.15, Paint=p) for x, y, z, a, p in ((-5.2, 3.8, 5.6, 170, '#ffffff'), (2.4, 4.4, 7.4, 190, '#ffd070'), (4.8, 3.6, 14.8, 220, '#ff9ac8'), (-5.4, 4.2, 18, 150, '#8fd0ff'))]; [R.float('Constel%d' % k, x, 4.6, z, a, 'Drift', 1.0, Glow='#ffe890*1') for k, x, z, a in ((0, -5.6, 7.6, 40), (3, 5.8, 8.4, -40), (1, 0, 17.4, 0))]; [R.float('BubbleW%d' % k, x, y, z, 0, 'Drift', 1.4, Glow='#fff0a0*1') for k, (x, y, z) in enumerate(((-8.6, 3.0, 9.4), (8.8, 3.4, 13.0), (-2.6, 4.4, 20.6)))]; R.moths(9, seed=100, y=(2.8, 4.6)); R.put('BroomSweep', -2.6, 7.0, 60, loose=True, name='Sweep')
    R.lamp(0, 4.8, 11, '#ffe0b0', 16, 1.5); R.lamp(0, 4.0, 22, '#ffd0a0', 13, 1.3); [R.lamp(q * 10.6, 3.2, 10, '#ffc8a0', 10, 1.1) for q in (-1, 1)]; R.lamp(0, 2.6, 5.4, '#ffd8b0', 8, .9); [R.lamp(q * 7.5, 3.6, 2.4, '#ffd0a0', 9, .9) for q in (-1, 1)]


def common(L, i=12):
    """The common room, over the south gate: the kettle on, a ring of cushions round it, games up a step, desks under a loft of blankets, the great window over
    the sea wall and its dorms, and a second key desk for whoever comes in from that side."""
    R = Room(L, i, 'Kettle', 2, up=True, Floor='TeaTiles', Floor2='Quilt', Side='Beams', Step='Planks', Deck='Planks', Paper='TeaPaper', Ceil='CeilCream', Trim='Beams', Wood='Beams'); R.c = c = '#c84a72'; g = dict(Glow=GOLD); P = ('#ffb050', '#3a9a92', '#c84a72', '#5a6ad0')
    R.put('KettleHearth', 0, 9.6, 0, solid=.95, Flame='#ffb050*1'); R.mark('fire', 0, 9.6, 0, .5, size=.7); R.mark('steam', 0, 9.6, 0, 1.75, r=.25); R.put('Rug0', 0, 9.6, 0, .012, scale=1.55, Paint=c)
    for k, a in enumerate((40, 65, 90, 115, 140, 220, 245, 270, 295, 320)):          # on the ring: cushions, whoever's sitting turned to the fire
        p = pt(4.2, a); R.put('FloorCushion%d' % (k % 3), p[0], 9.6 + p[2], a, scale=1.05, Paint=P[k % 4], Cloth=('#ffe8c8', '#c8f0e0')[k % 2]); R.mark('seat', p[0], 9.6 + p[2], a + 180, h=.26)
    for k, a in enumerate((52, 128, 232, 308)):
        p = pt(4.3, a); R.put('SideTab', p[0], 9.6 + p[2], k * 40, scale=.8, Paint=P[k], **g); R.mark('mug', p[0], 9.6 + p[2], 0, .56)
    # up a step on the right: games
    R.put('ChessTable', 10.2, 5.4, 90, solid=.9, scale=1.0); [R.put('Room/SideChair', 10.2 + d * 1.25, 5.4, 90 - d * 90, sit=.5, Paint='#3a9a92') for d in (-1, 1)]; R.put('FourBoard', 10.6, 10.0, 90, Paint='#3a68d8', solid=.8, scale=.92); R.mark('fours', 10.6, 10.0, 90); [R.put('Room/Stool', 10.6 + d * 1.35, 10.0, 0, sit=.62) for d in (-1, 1)]; table(R, 10.6, 14.6, '#3a9a92', 3, 4)
    # under the loft: desks and shelves; up in it: blankets, a fort, a lamp
    [R.wallside('Room/WritingDesk', -1, z, off=.75, solid=.9, **g) for z in (5.2, 9.0, 12.8)]; [R.put('Room/SideChair', -(half(z) - 1.6), z + .1, 90 + d, sit=.5, Paint=P[k]) for k, (z, d) in enumerate(((5.2, 10), (9.0, -8), (12.8, 16)))]; [R.wallside('Room/BookShelf%d' % k, -1, z, solid=.95, **g) for k, z in ((0, 7.1), (1, 10.9), (0, 14.8))]; R.put('BookTower0', -9.0, 15.4, 30, solid=.6); R.put('Heap7', -9.0, 6.6, 20)
    R.put('BlanketFort', -9.9, 4.2, 60, up=3.3, solid=.7, Paint='#8a5cf0', **g); R.mark('seat', -9.8, 4.3, 60, up=3.3, h=.28); R.put('Mattresses1', -10.8, 8.4, 90, up=3.3, solid=.6, Paint='#ffb050'); [R.mark('seat', -10.8, 8.4 + d, 90, .6, 3.3, h=.25) for d in (-.4, .4)]; [R.put('FloorCushion%d' % (k % 3), x, z, k * 70, up=3.3, scale=1.1, Paint=P[k], Cloth='#ffe8c8') for k, (x, z) in enumerate(((-9.0, 11.2), (-10.6, 12.4), (-9.0, 13.6), (-11.8, 11.0)))]; [R.mark('seat', x, z, y, up=3.3, h=.28) for x, z, y in ((-9.0, 11.2, 200), (-10.6, 12.4, 90), (-9.0, 13.6, 330))]; R.put('LampTall', -12.0, 14.0, up=3.3, Cloth='#ffe0b0', Glow='#ffd070*1'); R.put('Room/BookShelf1', -W(15.4) + .1, 15.4, 90, up=3.3, **g); R.put('PetHouse0', -8.6, 15.6, 200, up=3.3, solid=.6, Paint=c, Leaf='#6fc04a', **g)
    # on the dais: the window and its long seat, two sofas to watch the sea from, a glass on the dorms' lights, the key desk
    [R.put('FloorCushion%d' % (k % 3), x, 25.3, 180, scale=.9, Paint=P[k % 4], Cloth='#ffe8c8') for k, x in enumerate((-3.9, -1.3, 1.3, 3.9))]; [R.mark('seat', x, 25.2, 180, h=.24) for x in (-3.9, -1.3, 1.3, 3.9)]; [R.put('Room/Couch', q * 2.5, 21.6, 0, sit=.55, scale=1.12, Paint=(c, '#5a6ad0')[q > 0], solid=.9) for q in (-1, 1)]; R.put('Room/TeaTable', 0, 22.9, 0, scale=1.1, solid=.8); R.put('Litter1', 0, 22.9, 40, .93, scale=.9, Paint=c, **g); R.put('ScopeSmall', 5.9, 24.2, 20, solid=.5)
    R.put('KeyWall', -9.6, 23.6, 148, solid=True, Paint=c, **g); p = pt(.03, 148); R.mark('desk', -9.6 + p[0], 23.6 + p[2], 148, 1.98, name='Kettle'); R.lamp(-8.4, 3.6, 21.4, '#ffd8a0', 8, 1.3)
    [R.far(m, x, scale=s, off=.05, solid=.9, **k) for m, x, s, k in (('Range', 8.2, .95, dict(Paint='#3a9a92', Flame='#ffb050*1')), ('Room/PotionCabinet', 11.0, 1.0, g))]; R.put('BreadShelf', 12.9, 22.2, -80, solid=.9); R.put('SnackCart', 7.6, 20.9, 150, solid=.8, Paint='#ffb050', Glass='#ffe8b0*0.6')
    # by the way in
    R.put('Room/CoatStand', -3.7, 1.7, 0, Paint=c); R.put('HatStand', 3.7, 1.7, 40, scale=.95, Paint='#3a9a92', Cloth='#ffd070'); R.put('Sight/LuggageCart', 5.6, 3.0, 70, solid=.7, Paint='#c84a30'); R.put('Room/Trunk', -4.6, 3.8, 160, solid=.9); R.put('BookTower1', 5.2, 16.4, 0, solid=.6); R.sides('_ _ _ _ w5+h2 _', 'w1+h7 w9 w2+h9 _ w6+t _', paint=c, glow=GOLD)
    [R.hang(k, x, z, 7.0, 1.1) for k, x, z in ((3, 3.2, 5.0), (1, -3.4, 14.8), (5, 9.4, 8.0), (0, 6.4, 20.6), (2, -4.2, 20.8), (4, 12.0, 17.8))]; R.put('Swag', -5.9, 25.78, 180, 0, scale=(.62, .98, 1), Cloth=c); R.put('Swag', 5.9, 25.78, 180, 0, scale=(.62, .98, 1), Cloth=c)
    R.float('KnitAir', -2.9, 1.6, 20.6, 60, 'Knit', 1.0, Cloth='#ffb050'); R.float('PourPot', 1.9, 1.75, 8.4, 200, 'Pour', 1.2, Paint='#3a9a92'); R.float('CandleRing', 0, 4.9, 15.6, 0, 'Drift', 1.4, Glow='#ffd070*1'); R.float('ChessAir', 10.2, 2.1, 5.4, 30, 'Drift', .9, **g); R.put('BroomSweep', 4.6, 17.4, 100, loose=True, name='Sweep'); R.float('Islet21', 6.0, 4.6, 12.0, 20, 'Drift', 1.3, Leaf='#6fc04a', Petal='#ff9ac8', **g); [R.float('Constel%d' % k, x, 5.0, z, a, 'Drift', 1.0, Glow='#ffe890*1') for k, x, z, a in ((2, -4.6, 7.0, 40), (4, 3.6, 19.2, 150))]; R.moths(9, seed=170, y=(2.8, 4.8), x=(-6, 11))
    R.lamp(0, 1.6, 9.6, '#ff9a50', 13, 1.8); R.lamp(0, 5.0, 16, '#ffd8a8', 14, 1.3); R.lamp(10.4, 4.0, 10, '#ffd0a0', 11, 1.2); R.lamp(-10.4, 2.3, 9, '#ffc080', 10, 1.2); R.lamp(-10.4, 5.4, 9.6, '#ffc8a0', 10, 1.1); R.lamp(0, 3.6, 23, '#e8d8ff', 12, 1.2); R.lamp(9.6, 3.0, 22, '#ffc890', 10, 1.2); R.mark('lampswitch', 3.75, 1.2, 0, 1.5, group='Kettle')


SUITES = (('Moonrise', 13, -1, '#5a6ad0', '#ffd070'), ('Rosewood', 13, 1, '#c84a72', '#8fd0a0'), ('Seaglass', 11, -1, '#3a9a92', '#ffb050'), ('Starling', 11, 1, '#8a5cf0', '#ff9ac8'))


def suites(L):
    for i in (13, 11):
        R = Room(L, i, 'Suites', 6, up=True, Cloth='LoomRug', Floor='MoonRug' if i == 13 else 'TideFloor', Floor2='RoseParquet' if i == 13 else 'NestFloor', Side='Beams', Step='Planks', Deck='Planks', Paper='MoonPaper' if i == 13 else 'ShellPaper', Paper2='RosePaper' if i == 13 else 'StarlingPaper', Ceil='CeilCream' if i == 13 else 'CeilSky', Trim='Beams', Wood='Beams'); L.group = 'Landing%d' % i; c = '#5a6ad0' if i == 13 else '#8a5cf0'
        R.put('Rug1', 0, 2.8, 0, .012, scale=(2.2, 1, .9), Cloth='Rug'); [R.put('Room/SeatBench', q * 2.6, 4.2, 180, scale=1.4, sit=.62, Paint=c) for q in (-1, 1)]; [R.put('PlantTall%d' % (q > 0), q * 8.8, 1.9, 0, Pot='#ffd070', Paint=c, Leaf='#6fc04a', Glow=GOLD) for q in (-1, 1)]; [R.put('LampTall', q * 4.3, 1.6, Cloth='#ffe0b0', Glow='#ffd070*1') for q in (-1, 1)]; R.sides('w2+h8 _ _ _ _ _', 'w1+h4 _ _ _ _ _', paint=c)
        with R.here():
            L.put('Room/Portrait', (0, 3.2, 4.55), 180, 1.1); [L.put('Starfall/WallBit%d' % k, (x, 2.6, 4.56), 180, 1.0, Glow=GOLD) for k, x in ((0, -3.2), (6, 3.2), (5, -9.6), (9, 9.6))]
        R.lamp(0, 4.8, 2.8, '#ffd0a0', 12, 1.3); R.moths(3, (-8, 8), (1.6, 4.0), (2.8, 4.2), seed=i)
        for n, (name, bay_, q, c, c2) in enumerate(SUITES):
            if bay_ != i:
                continue
            L.group = 'Suite' + name; X = lambda x: q * x; g = dict(Glow=GOLD)
            R.mark('lock', X(6.1), 4.5, 180, 1.3, group=name); R.mark('lampswitch', X(7.5), 5.0, 0, 1.4, group=name); R.mark('sign', X(6.1), 4.5, 180, 3.2, text=name)
            R.put('Range', X(2.75), 5.35, 0, solid=.9, scale=.9, Paint=c, Flame='#ffb050*1'); R.wallside('Room/Hearth', q, 11.4, up=.36, off=.3, scale=.92, Crystal='#ffb050*0.6', solid=.9); R.mark('hearth', X(half(11.4) - 1.2), 11.4, -q * 90, 0); R.put('Room/HearthRug%d' % (n % 2), X(half(11.4) - 3.0), 11.4, 90, .012)
            R.put('Room/Couch', X(8.9), 11.4, q * 90, scale=1.2, sit=.55, Paint=c, solid=.9); R.put('Room/ArmChair', X(10.4), 8.6, q * 30, sit=.52, Paint=c2); R.put('Room/ArmChair', X(10.6), 14.2, 180 - q * 30, sit=.52, Paint=c2); R.put('Room/TeaTable', X(10.4), 11.4, 20, solid=.8); R.put('Litter%d' % (1, 6, 7, 2)[n], X(10.4), 11.4, 60, .93, scale=.8, Paint=c2, **g); R.wallside('WallBit%d' % (1, 0, 9, 8)[n], q, 7.17, 2.7, .36, Paint=c, **g); R.wallside('Room/BookShelf%d' % (n % 2), q, 15.4, up=.36, solid=.9, **g); R.put('LampTall', X(half(6.6) - .8), 6.6, Cloth='#ffe0b0', Glow='#ffd070*1'); R.put('SideTab', X(8.4), 13.4, 40, Paint=c2, Glow='#ffd070*1')
            table(R, X(4.0), 9.6, c2, (7, 1, 8, 6)[n], 3); R.put('Rug0', X(4.0), 9.6, 0, .011, scale=1.0, Paint=c); R.put('Heap%d' % (0, 2, 9, 6)[n], X(3.0), 13.0, 30 * n, Paint=c, **g); None
            with R.here():
                None; x = X(half(3.0)); L.put('Starfall/MirrorBig1', (X(9.6), 2.55, 4.98), 0, 1.0); L.mark('mirror', (X(9.6), 2.55, 5.03), 180, w=2.4, h=3.4, group=name)
            # under the loft: the bath behind its screen, clothes
            R.put('TubBath', X(3.2), 23.2, 0, solid=.9, Paint=c2); R.mark('seat', X(3.5), 23.2, 270, .0, h=.35); R.mark('steam', X(3.2), 23.2, 0, .9, r=.6); R.put('Divider1', X(3.4), 20.6, 6 * q, solid=.9); R.put('Divider1', X(6.3), 23.6, 90, solid=.9); R.far('Wardrobe', X(8.8), off=.45, solid=.9, Paint=c, Glow='#ffe080*1'); R.far('Vanity', X(11.6), Paint=c2, off=.05); R.put('Room/Stool', X(11.6), 24.2, 0, sit=.55); R.put('HatStand', X(12.9), 21.6, 0, scale=.95, Paint=c, Cloth=c2); R.put('Heap8', X(8.6), 20.2, 60, Paint=c); R.put('Room/Trunk', X(11.4), 19.4, 200, solid=.9); R.put('PlantTall%d' % (n % 2), X(5.6), 18.9, 0, Pot=c2, Paint=c2, Leaf='#6fc04a', **g); R.put('Rug0', X(9.6), 22.2, 0, .012, scale=.9, Paint=c2)
            # up in it: the bed, the stars
            up = 3.1; R.put('GrandBed0', X(8.2), 23.6, 180, up=up, scale=1.2, Cloth=c, Paint=c2, Paper='Stars', solid=.9); [R.mark('seat', X(8.2) + d, 21.7, 180, up=up, h=.92) for d in (-.75, .75)]; [R.put('Room/Nightstand', X(8.2) + d, 25.0, 180, up=up, scale=1.1) for d in (-2.1, 2.1)]; R.put('SkyEgg', X(5.2), 19.6, 40, up=up, Glow='#ffe890*1', scale=1.1); R.put('Room/WritingDesk', X(half(20) - .75), 20.0, -q * 90, up=up, **g); R.put('Room/SideChair', X(half(20) - 1.6), 20.0, q * 90 - 14, up=up, sit=.5, Paint=c); R.put('Nook', X(3.4), 25.75, 180, up=up, solid=True, Paint=c2, Cloth=c2, Paper='Stars', **g); [R.mark('seat', X(3.4) + d, 24.7, 180, up=up, h=.62) for d in (-.6, .6)]; R.put('Heap%d' % (1, 2, 0, 1)[n], X(12.6), 23.4, 40, up=up, Paint=c, **g); R.put('LampTall', X(11.6), 25.0, up=up, Cloth='#ffe0b0', Glow='#ffd070*1'); R.put('Rug0', X(8.0), 20.4, 0, .012, up, 1.0, Paint=c); R.put('FloorCushion%d' % (n % 3), X(7.4), 19.2, 0, up=up, scale=1.2, Paint=c2, Cloth='#ffe8f0'); R.put('PlantTall%d' % ((n + 1) % 2), X(2.4), 19.0, 0, up=up, scale=.85, Pot=c, Paint=c, Leaf='#6fc04a', **g)
            [R.hang(k, X(x), z, 7.0, 1.0) for k, x, z in (((3, 1, 0, 5)[n], 5.0, 8.0), ((0, 4, 5, 3)[n], 9.6, 19.6), ((1, 0, 1, 6)[n], 11.0, 9.0))]; R.moths(4, tuple(sorted((X(2.2), X(11.4)))), (6, 23), (3.6, 4.8), seed=n * 5 + 3); R.float(('Constel3', 'Islet21', 'SkyFish1', 'Islet20')[n], X(6.4), 5.0, 13.6, 40 * n, ('Drift', 'Drift', 'School', 'Drift')[n], (.9, 1.3, .7, 1.3)[n], Glow='#ffe890*1', **(dict(Leaf='#6fc04a', Petal='#ff9ac8') if 'Islet' in ('Constel3', 'Islet21', 'SkyFish1', 'Islet20')[n] else {})); (R.put('KnitAir', X(8.9), 12.6, 60, loose=True, name='Knit', Cloth=c2) if n % 2 else R.float('PourPot', X(4.4), 2.0, 9.4, 40, 'Pour', 1.2, Paint=c)); R.put('BroomSweep', X(5.6), 15.4, 50 * n, loose=True, name='Sweep')
            R.lamp(X(5), 5.2, 10, '#ffd0a0', 13, 1.3); R.lamp(X(half(11) - 1.6), 1.6, 11.4, '#ff9a50', 8, 1.5); R.lamp(X(7), 5.6, 22, '#ffd8b0', 12, 1.2); R.lamp(X(6), 2.3, 21.6, '#ffe0c8', 10, 1.2)


def sleepover(L, i=14):
    R = Room(L, i, 'Sleepover', 10, up=True, Floor='DreamCarpet', Floor2='Quilt', Side='Quilt', Step='Planks', Paper='SheepPaper', Ceil='Stars', Trim='Gold', Wood='Beams'); R.c = c = '#8a5cf0'; P = ('#ff9ac8', '#8fd0ff', '#ffd070', '#b08aff')
    for k in range(20):                                                 # cushions all over the nest
        a = k * 137.5; r = (3.0, 7.0, 5.1, 6.6)[k % 4] + .5 * ((k * 7) % 3 - 1); p = pt(r, a); R.put('FloorCushion%d' % (k % 3), p[0], 13.0 + p[2], a, scale=1.2, Paint=P[k % 4], Cloth=('#ffe8c8', '#c8f0e0')[k % 2]); k % 2 or R.mark('seat', p[0], 13.0 + p[2], a + 180, h=.28)
    R.put('SkyEgg', 0, 13.0, 0, scale=1.4, solid=.6, Glow='#ffe890*1'); [R.put('Heap2', x, z, k * 80, scale=1.1, Paint=P[k]) for k, (x, z) in enumerate(((-2.0, 11.0), (2.4, 15.2), (-6.0, 16.4), (6.2, 9.4)))]
    R.put('BlanketFort', -10.6, 19.6, 120, solid=.7, Glow='#ffd070*1', Paint=c); R.mark('seat', -10.4, 19.5, 120, h=.28); R.put('BlanketFort', 10.8, 6.0, -90, solid=.7, Glow='#ffd070*1', Paint=c); R.mark('seat', 10.6, 6.0, -90, h=.28); R.put('Mattresses0', 11.2, 19.4, -30, solid=.8, Paint='#ff9ac8'); R.mark('seat', 11.2, 19.4, 150, 2.2, h=.2); R.put('Mattresses1', -10.6, 6.4, 30, solid=.6, Paint='#ffd070'); [R.mark('seat', -10.6 + d, 6.4, 90, .6, h=.25) for d in (-.4, .4)]; R.put('MoonSeat', 0, 24.4, 180, scale=1.15, Glow='#ffe890*0.8'); R.mark('seat', 0, 24.2, 180, .6, h=.62); [R.far('GrandBed1', x, off=.85, Cloth='#6a5ad0', Paint='#ff9ac8', solid=.95) for x in (-9.6, -5.6, 5.6, 9.6)]; [R.mark('seat', x, 24.2, 180, h=.6) for x in (-9.6, -5.6, 5.6, 9.6)]
    R.sides('w2+h8 w1 S w9 _ _', 'w0+h6 _ S w1+h6 _ _', glow='#ffc0f0*0.9', paint=c); [R.put('LampTall', x, z, Cloth='#ffd0f0', Glow='#ffc0f0*1') for x, z in ((-9.0, 2.4), (8.8, 2.4), (-2.6, 23.4))]; R.put('SnackCart', -4.6, 2.6, 20, solid=.8, Paint='#ff9ac8', Glass='#ffe8b0*0.6'); R.put('PlantTall1', 4.4, 2.0, 0, Pot='#ff9ac8', Paint='#ff9ac8', Leaf='#6fc04a', Glow=GOLD)
    [R.float('Room/Cloud', x, y, z, k * 50, 'Cloud', s, Paint='#ffe0f4') for k, (x, y, z, s) in enumerate(((-6.4, 4.4, 9, 1.2), (5.6, 4.8, 17, 1.3), (-3.0, 5.0, 18.6, 1.0), (8.2, 4.2, 11, 1.0), (2.2, 5.2, 7.4, 1.1), (-8.6, 4.6, 15, 1.1)))]; [R.float('Constel%d' % k, x, 4.4, z, a, 'Drift', 1.0, Glow='#ffe890*1') for k, x, z, a in ((3, 0, 16.4, 0), (0, -4.6, 11, 60), (2, 4.8, 12.6, -60))]; [R.float('Hang%d' % k, x, 5.7, z, k * 40, 'Sway', 1.0, Paint='#ff9ac8', Glow='#ffd070*0.9', Leaf='#6fc04a') for k, x, z in ((0, -8.4, 4.6), (3, 8.6, 14.6), (1, -8.8, 12.0), (0, 0, 4.4))]; R.moths(7, seed=120, glow='#ffc0f0*1', y=(2.6, 4.4)); R.float('RuneRing2', 0, .03, 13.0, 0, 'Spin', 3.6, Glow='#ffc0ff*0.6'); R.float('PopTub', -4.0, 2.4, 4.0, 0, 'Drift', 1.4, Paint='#ff9ac8')
    R.lamp(0, 4.6, 13, '#d0b0ff', 16, 1.3); R.lamp(0, 2.6, 22.6, '#ffc8e8', 13, 1.2); [R.lamp(q * 10.4, 2.0, z, '#ffd0a0', 8, 1.2) for q, z in ((-1, 19), (1, 6))]; R.mark('lampswitch', 3.0, 1.2, 0, 1.5, group='Sleepover'); R.mark('lock', 0, .5, 180, 0, up=0, group='Sleepover')


def den(L, i=10):
    R = Room(L, i, 'Den', 1, up=True, Floor='LeafFloor', Floor2='Rug', Side='Beams', Step='Planks', Paper='FernPaper', Ceil='CeilWalnut', Trim='Beams', Wood='Beams'); R.c = c = '#3a7a58'; g = dict(Glow=GOLD)
    R.sides('N N N N N _', 'N N N N N _', paint=c, glow='#ffd070*1'); R.far('Room/GreatHearth', 0, scale=1.0, Stone='Stone', solid=.9); R.mark('hearth', 0, 25.0, 180); [R.put('Room/Couch' if k % 2 == 0 else 'Room/ArmChair', 4.2 * math.sin(a), 21.4 + 3.6 * math.cos(a), math.degrees(a) + 180, scale=1.08, sit=.55, Paint=(c, '#8a3a50')[k % 2], solid=.9) for k, a in enumerate(np.radians((90, 135, 180, 225, 270)))]; R.put('Room/HearthRug1', 0, 21.6, 0, .012, scale=1.3); R.put('Room/TeaTable', 0, 20.8, solid=.8); R.put('Litter1', 0, 20.8, 0, .88, scale=.8, Paint=c); R.put('Room/FireIrons', 3.8, 24.9, 180)
    [R.put('FloorCushion%d' % (k % 3), 3.85 * math.sin(a), 8.4 + 3.85 * math.cos(a), math.degrees(a), scale=1.1, Paint=('#ffb050', c, '#c84a72', '#5a6ad0')[k % 4], Cloth='#ffe8c8') for k, a in enumerate(np.linspace(0, math.tau, 9)[:-1])]; [R.mark('seat', 3.85 * math.sin(a), 8.4 + 3.85 * math.cos(a), math.degrees(a) + 180, h=.28) for a in np.linspace(0, math.tau, 9)[:-1:2]]; R.put('Room/TeaTable', 0, 8.4, 0, scale=1.3, solid=.8); R.put('Litter11', 0, 8.4, 0, 1.13, scale=1.1, Glow='#a0ffd0*1'); [R.put('Hammock', x, z, a, scale=.95, Cloth=cc) for x, z, a, cc in ((-6.4, 14.4, 60, '#ffb050'), (6.4, 14.4, -60, '#c84a72'))]; [R.mark('seat', x, z, a, h=.6) for x, z, a in ((-6.4, 14.4, 150), (6.4, 14.4, 210))]
    [R.put('Divider0', q * 6.0, 3.0, q * 20, solid=.9, Paint=c, **g) for q in (-1, 1)]; [R.put('PlantTall%d' % (q > 0), q * 6.8, 22.4, 0, Pot='#ffb050', Paint=c, Leaf='#6fc04a', **g) for q in (-1, 1)]; [R.put('Room/BookcaseBig%d' % (q > 0), q * (half(23.9) - .4), 23.9, -q * 90, scale=.64, solid=.9, **g) for q in (-1, 1)]
    [R.hang(k, x, z, 6.9 - .9 * (abs(x) > 5), 1.1) for k, x, z in ((4, -5.4, 6), (4, 5.4, 6), (1, 0, 13), (2, -3.6, 16), (4, 4, 17.4))]; R.moths(8, seed=130, glow='#d0ffa0*1', y=(2.6, 4.4), x=(-8, 8)); R.sprites(3, ((-3.2, 2.0, 5.4), (3.4, 2.4, 11), (-7, 2.4, 18)), '#c8ffa0*1', 1.3); R.float('Islet21', 5.6, 4.0, 9.6, 0, 'Drift', 1.3, Leaf='#6fc04a', Petal='#ff9ac8', Glow='#ffd070*1'); R.float('CandleRing', 0, 3.8, 8.4, 0, 'Drift', 1.2, Glow='#ffd070*1'); R.put('KnitAir', -4.6, 19.0, 0, loose=True, name='Knit', Cloth='#ffb050'); R.mark('pollen', 0, 12, 0, 2.5, r=9, colour='#ffe0a0')
    R.lamp(0, 2.2, 22, '#ff9a50', 14, 1.8); R.lamp(0, 4.4, 8.4, '#ffd8a0', 13, 1.2); [R.lamp(q * 9.6, 3.0, 12, '#c8ffa0', 10, .9) for q in (-1, 1)]; R.mark('lampswitch', 3.0, 1.2, 0, 1.5, group='Den'); R.mark('lock', 0, .5, 180, 0, up=0, group='Den')


def studio(L, i=7):
    R = Room(L, i, 'Studio', 9, Glass='#fff2d8*0.85', up=True, Floor='SplashBoards', Floor2='Rug', Side='Beams', Step='Planks', Deck='Planks', Paper='SwatchPaper', Ceil='CeilCream', Trim='Beams', Wood='Beams'); R.c = c = '#e87a5a'; g = dict(Glow=GOLD)
    for k, a in enumerate((165, 205, 245, 285, 125)):                       # round whoever's sitting
        x, z = 5.6 + 4.6 * math.sin(math.radians(a)), 10.6 + 4.6 * math.cos(math.radians(a)); R.put('EaselPic%d' % (k % 4), x, z, a, solid=.6); p = pt(1.0, a); R.put('Room/Stool', x + p[0], z + p[2], 0, sit=.62)
    R.put('Room/ArmChair', 5.6, 10.6, 200, sit=.52, Paint='#8a5cf0'); R.put('Room/Bust', 7.0, 11.4, 200, scale=.9); R.mark('pens', 3.0, 13.6, 0); R.put('InkStand', 3.0, 13.6, 0, scale=1.05, Paint='#4fae6a'); R.put('InkStand', -3.6, 6.0, 0, scale=1.05, Paint=c); R.mark('pens', -3.6, 6.0, 0); [R.put('EaselPic%d' % k, x, z, a, solid=.6) for k, x, z, a in ((1, -7.4, 5.4, 60), (2, -8.4, 9.4, 90), (0, -7.2, 13.0, 110))]; [R.put('Room/Stool', x, z, 0, sit=.62) for x, z in ((-6.3, 6.0), (-7.2, 9.4), (-6.1, 12.6))]; table(R, -2.6, 10.4, c, 0, 3)
    [R.put('PotWheel', x, z, a, solid=.7, Paint=c) for x, z, a in ((-3.0, 18.4, 0), (-8.6, 19.6, 60), (-3.0, 22.4, 120))]; R.put('Kiln', -12.4, 23.4, 110, scale=1.0, solid=.8, Paint=c, Flame='#ffb050*1'); R.mark('fire', -11.8, 23.0, 0, .6, size=.5); [R.wallside('Street/JarShelf', -1, z, 2.3, .4, scale=1.4, Pot=p) for z, p in ((17.6, c), (19.7, '#5a9ad0'), (21.4, '#ffd070'))]; R.far('Room/PotionCabinet', -8.0, **g); R.far('PotBench', -4.4, off=.4, Pot=c, Leaf='#6fc04a', solid=.9)
    [R.far('Room/ChalkBoard', x, 2.2, up=3.4, scale=.62) for x in (-9.4, -3.4)]; table(R, -9.6, 19.6, c, 4, 3, up=3.4); table(R, -3.4, 18.4, '#8fd0a0', 0, 3, up=3.4); R.put('InkStand', -6.6, 21.8, 0, up=3.4, Paint='#8a5cf0'); R.mark('pens', -6.6, 21.8, 0, up=3.4); corner(R, -11.2, 23.0, 100, '#8a5cf0', 6, 3.4, couch=False); R.put('EaselPic3', -.4, 21.4, 230, up=3.4, solid=.6); R.put('Heap7', .4, 16.4, 0, up=3.4); R.put('Room/BookShelf0', -W(17.2) + .1, 17.2, 90, up=3.4, **g)
    R.sides('w1+h7 w5 w4+h5 _ _ _', 'w1+t K0 w9+h7 w8+d B0 _', paint=c); [R.front('WallBit%d' % k, x, 2.6, Paint=c, **g) for k, x in ((1, -4.6), (0, 4.6))]; [R.put('Heap%d' % h, x, z, a, Paint=c, **g) for h, x, z, a in ((5, 1.0, 5.0, 0), (7, 10.8, 5.0, 40), (9, 11.2, 21.6, 0), (3, 3.6, 21.8, 30))]; R.put('Room/BeastStatue', 6.4, 18.8, 210, scale=1.0, solid=.9, Glow='#fff0a0*0.8'); R.put('PlantTall0', 3.6, 2.0, 0, Pot=c, Paint=c, Leaf='#6fc04a')
    [R.float('BrushAir', x, y, z, a, 'Paint', s) for x, y, z, a, s in ((-5.6, 2.8, 8.0, 40, 1.2), (3.2, 3.0, 8.2, 200, 1.2), (6.0, 3.6, 15.8, 100, 1.4), (-2.6, 5.2, 20.2, 30, 1.1))]; R.float('QuillAir', -3.4, 5.4, 19.4, 150, 'Write', 1.0, Glow='#ffe080*1'); [R.float('Crane', x, y, z, a, 'Post', 1.1, Paint=p) for x, y, z, a, p in ((0, 4.6, 4.6, 40, '#8fd0ff'), (8.4, 4.4, 14, 140, '#ffd070'), (-1.4, 5.0, 12.6, 250, '#ff9ac8'))]; [R.hang(k, x, z, 6.9, 1.2) for k, x, z in ((6, 0, 7.4), (5, 9.0, 8.0), (0, -8.6, 6.4), (3, 5.0, 20.8))]; R.moths(6, seed=140, y=(3.2, 5.2), x=(-9, 11), z=(3, 14))
    R.lamp(-3, 5, 8, '#fff0d8', 14, 1.4); R.lamp(6, 4.6, 11, '#ffe8c8', 13, 1.4); R.lamp(-5, 5.8, 20, '#fff0d8', 12, 1.2); R.lamp(-6, 2.4, 20, '#ffc890', 11, 1.3); R.lamp(7, 4, 21, '#ffd8b0', 11, 1.0)


def sky_bar(L, i=17):
    R = Room(L, i, 'SkyBar', 2, up=True, Floor='HexGlass', Floor2='LightFloor', Side='Trim', Step='Trim', Deck='Planks', Paper='BubblePaper', Ceil='Aurora', Trim='Gold', Wood='Beams'); R.c = c = '#5a6ad0'
    [R.far('Sight/BarBack', x, scale=1.05) for x in (-4.7, -1.57, 1.57, 4.7)]
    with R.here():
        L.mark('bar', (0, .7, 22.4), 180, w=11); L.mark('dance', (0, 0, 10.4), 0, r=5.3)
    [R.put('Sight/BarFront', -4.4 + 2.2 * k, 22.4, 180, scale=(1.0, .95, 1), solid=.95) for k in range(5)]; [R.put('Room/BarStool', -4.9 + 1.4 * k, 20.9, 0, sit=.78) for k in range(8)]; [R.mark('mug', -4 + 2 * k, 22.3, 0, 1.23) for k in range(5)]; [R.float('Shaker', x, 1.92, 22.4, k * 60, 'Pour', 1.0, Glow=g_) for k, (x, g_) in enumerate(((-3.4, '#ff9ae0*1'), (.4, '#8fe0ff*1'), (3.6, '#ffe080*1')))]; R.put('Heap9', 6.6, 24.6, 0, Glow=GOLD); R.put('Heap9', -6.6, 24.8, 60, Glow=GOLD)
    R.put('Decks', -9.6, 6.4, 64, solid=.9, Paint='#c84a72', Glow='#ff9ae0*1'); R.put('Drum', -11.2, 4.9, 0, Paint='#c84a72')
    for k, (q, z) in enumerate(((1, 6.2), (-1, 12.6), (-1, 17.2))):
        R.put('Booth', q * (half(z) - 2.1), z, -q * 90, scale=1.05, solid=True, Paint=(c, '#c84a72', '#8a5cf0')[k], Glow='#ffc0ff*1'); [R.mark('seat', q * (half(z) - 2.1 + d), z + e, y, h=.53) for d, e, y in ((1.2, 0, -q * 90), (.7, 1.1, 180 - q * 40), (.7, -1.1, -q * 40))]
    table(R, 7.4, 13.6, c, 3, 4, chair='Room/TubChair', r=1.35); table(R, -7.0, 21.4, '#c84a72', 8, 3, chair='Room/TubChair', r=1.35); corner(R, 10.4, 21.0, 0, '#8a5cf0', 8, 3.5, couch=True); R.put('ScopeSmall', 13.2, 24.8, 30, up=3.5); R.put('LampTall', 9.3, 18.4, up=3.5, Cloth='#e0c0ff', Glow='#e0a0ff*1'); R.put('CarpetFly', 10.6, 24.0, 10, .5, 3.5, .9, loose=True, name='Carpet', Cloth='#8a5cf0'); R.mark('seat', 10.6, 24.0, 190, .5, up=3.5, h=.2)
    R.sides('w9+h0 _ _ _ S w3', 'w2+h8 _ w0 w1 _ w8', glow='#e0a0ff*0.9', paint=c); [R.put('PlantTall%d' % (q > 0), q * 3.8, 1.9, 0, Pot='#ffd070', Paint=c, Leaf='#6fc04a', Glow='#ffc0ff*1') for q in (-1, 1)]; R.put('PetHouse1', 7.0, 17.6, 0, solid=.6, Glow='#a0d0ff*1')
    R.float('SkyModel', 0, 5.6, 10.4, 0, 'Spin', .8, Glow='#ffe080*1', Paint='#8a5cf0'); R.float('RuneRing2', 0, .03, 10.4, 0, 'Spin', 4.9, Glow='#ff9ae8*0.8'); [R.float('NoteRibbon', x, y, z, a, 'Drift', 1.0, Glow=g_) for x, y, z, a, g_ in ((-6.6, 4.0, 8.6, 50, '#ff9ae0*1'), (5.6, 4.4, 12.6, -40, '#8fe0ff*1'))]; [R.float('Constel%d' % k, x, 5.4, z, a, 'Drift', 1.0, Glow='#c0d8ff*1') for k, x, z, a in ((1, -4.0, 15.4, 20), (4, 4.2, 6.2, 160), (2, 0, 19.4, 0))]; [R.float('SkyFish%d' % k, x, y, z, a, 'School', .8, Glow='#ffe0a0*1') for k, x, y, z, a in ((1, -3.4, 4.6, 10, 40), (2, 3.6, 5.2, 11, 220), (0, 0, 4.2, 14.4, 130))]; R.moths(6, seed=150, glow='#d0b0ff*1', y=(2.8, 4.8)); R.mark('sparks', 0, 10.4, 0, .5, r=5, colour='#ff9ae0')
    R.lamp(0, 4.8, 10.4, '#b0a0ff', 15, 1.5); R.lamp(0, 3.6, 22.4, '#ffc080', 12, 1.6); R.lamp(-10, 3.2, 12, '#ff90d0', 11, 1.3); R.lamp(10, 3.0, 9, '#90b0ff', 11, 1.2); R.lamp(11, 6.0, 21.6, '#d0a0ff', 9, 1.2); R.mark('lampswitch', 3.0, 1.2, 0, 1.5, group='SkyBar')


def upstairs(L):
    welcome(L); common(L); suites(L); sleepover(L); den(L); studio(L); sky_bar(L)


def bare_up(L):
    say = {}
    for name, i, theme, c, ways in (('Welcome', 0, 'inn', '#5a6ad0', [([(0, 5), (0, 7)], 1.2), ([(0, 10.8)], 3.4), ([(0, 14), (0, 21)], 1.2), ([(-7.5, 1), (-7.5, 4)], 1.6), ([(7.5, 1), (7.5, 4)], 1.6)]), ('Kettle', 12, 'inn', '#c84a72', [([(0, 1), (0, 5)], 1.4), ([(0, 9.6)], 2.9), ([(0, 14), (0, 19)], 1.6), ([(-6.7, 13.0), (-6.7, 15.0)], .9), ([(-7.5, 21), (-5, 21)], 1.0)]), ('Sleepover', 14, 'bed', '#8a5cf0', [([(0, 13)], 4.0), ([(0, 5), (0, 9)], 1.0), ([(0, 21), (0, 24)], 1.0)]), ('Den', 10, 'bed', '#3a7a58', [([(0, 5), (0, 5.6)], 1.0), ([(0, 12.4), (0, 18)], 1.0)]), ('Studio', 7, 'art', '#e87a5a', [([(0, 5), (0, 14.6)], 1.0)]), ('SkyBar', 17, 'bar', '#5a6ad0', [([(0, 10.4)], 5.4), ([(0, 16), (0, 21)], 1.2)])):
        R = Room.__new__(Room); R.L, R.i, R.base, R.F, R.name, R.w, R.c = L, i, HALL + H, FLOORS[name], name, W, c; L.group = name; say[name] = [R.fill(theme, c, ways=ways, seed=i)] + [R.fill(theme, c, up=y, poly=poly, seed=i + 5) for y, poly in LOFTS[name]]
    for n, (name, i, q, c, c2) in enumerate(SUITES):
        R = Room.__new__(Room); R.L, R.i, R.base, R.F, R.name, R.w, R.c = L, i, HALL + H, FLOORS['Suites'], name, W, c; L.group = 'Suite' + name; say[name] = []
        for up, P in ((None, None), (3.1, [(q * .13, 17.6), (q * W(17.6), 17.6), (q * W(25.9), 25.9), (q * .13, 25.9)])):
            if up:
                say[name].append(R.fill('bed', c, up=up, poly=P, seed=n + 2))
            else:
                full = R.F.y; R.F = _Half(R.F, q); say[name].append(R.fill('bed', c, ways=[([(q * 6.1, 3), (q * 6.1, 9)], 1.1), ([(q * 6.1, 9), (q * 2.6, 16.6)], .8)], seed=n)); R.F = FLOORS['Suites']
    return say


class _Half:
    """One suite's half of its bay's floor."""
    def __init__(self, F, q):
        self.F, self.q, self.ramps = F, q, F.ramps

    def y(self, x, z):
        return self.F.y(x, z) if x * self.q > .3 and z > 5.0 else None
