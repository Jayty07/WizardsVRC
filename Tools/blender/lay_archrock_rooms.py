"""What's in each of Archrock's rooms (lay_archrock.py has the houses): who works there, what they've left lying about, and what the magic of the place gets
up to when nobody's looking. Each is laid out in its own frame: x along its front (to the right as you come at it from the street), z in from the door."""
import math

import numpy as np

import dorms
from floors import inside
from lay_archrock import BASE, CLIFF, GHOST, HUB, LAMP, ROOMS, SOUTH, STEAMER, UP1, UP2, UP3, WARM, Place, cliff, row, size
from props_archrock3 import NEXT
from props_starfall4 import DOOR, WALL_T
from rooms_archrock import FLOORS, HMID, HX, HZ0, HZ1, POOLS

LEAF = ('#7aa858', '#8ab84a', '#5a9860')
BLOOM = ('#ff7a9a', '#ffd060', '#ff9a50', '#e0a0ff', '#ffffff')


def place(L, name, **wear):
    w, d, st = size(name); L.last = Place(L, 'Room' + name, row(name), FLOORS[name], w / 2 - .15, d, **wear); return L.last


# ------------------------------------------------------------------ the clutter of people living somewhere: (model, how far it reaches, how big, what else)
def bits(c):
    """Only small things, for the corners that are left."""
    a = [('Street/Jar0', .5, 1.0, dict(Pot=c[0])), ('Room/BookPile0', .5, 1.0, {}), ('Street/Candles0', .4, 1.0, {}), ('Starfall/LampTall', .5, 1.0, dict(Glow='#ffd070*1', Paint=c[1])), ('Green/PotCactus', .5, 1.1, dict(Leaf='#7aa858', Petal='#ff7a9a', Pot=c[0])), ('Room/BookPile1', .5, 1.0, {}), ('Street/Jar2', .5, .9, dict(Pot=c[1])), ('Room/ScrollBasket', .45, .9, {})]
    return lambda k, r: [(m, q, s, dict(kw)) for m, q, s, kw in (a[k % len(a)], a[(k + 3) % len(a)])]


def clutter(theme, c):
    small = [('Street/Jar0', .5, 1.0, dict(Pot=c[0])), ('Street/Basket1', .6, .9, {}), ('Street/Basket3', .6, .9, {}), ('Room/BookPile0', .5, 1.0, {}), ('Street/Candles0', .4, 1.0, {}), ('Starfall/Heap4', .6, .9, dict(Paint=c[0])), ('Starfall/Heap8', .6, .9, dict(Paint=c[1])), ('Room/Trunk', .8, .9, {}), ('PaperLights', .6, 1.0, {}), ('Starfall/LampTall', .5, 1.0, dict(Glow='#ffd070*1', Paint=c[1]))]
    sets = dict(
        shop=[('Street/Crate0', .8, .8, {}), ('Street/Barrel', .6, .9, {}), ('Street/Sacks0', .8, 1.0, {}), ('Street/StandingCrate', .7, 1.0, {}), ('PickleKeg', .6, 1.0, {}), ('Street/RopeCoil', .8, .8, {}), ('Street/Basket0', .7, 1.0, {}), ('Sacks', 1.0, .9, {})],
        cosy=[('BarrelSeat', .75, 1.0, dict(Fabric=c[0])), ('RockChair', .8, 1.0, dict(Fabric=c[1])), ('CushionPile1', 1.2, .9, dict(Paint=c[0], Fabric=c[1])), ('CushionPile0', 1.2, .85, dict(Paint=c[1], Fabric=c[0])), ('Room/Trunk', .8, .9, {}), ('Room/TeaTable', .6, 1.0, {}), ('Starfall/BookTower0', .7, .5, {}), ('Green/PotAgave', .6, 1.1, dict(Leaf='#7aa858', Pot=c[0]))],
        green=[('Scrub0', 1.2, .8, {}), ('Scrub3', 1.2, .8, {}), ('Scrub1', 1.2, .8, {}), ('Green/PotAgave', .6, 1.2, dict(Leaf='#7aa858', Pot=c[0])), ('Green/PotCactus', .5, 1.2, dict(Leaf='#7aa858', Petal=c[1], Pot=c[0])), ('Green/PotFlowers0', .6, 1.1, dict(Petal=c[1], Pot=c[0])), ('Green/Agave', .7, 1.1, dict(Leaf='#7aa858'))],
        barn=[('HayMound1', 1.1, .7, {}), ('Street/Hay', 1.1, .8, {}), ('Street/Barrel', .6, .9, {}), ('Street/Crate1', .8, .8, {}), ('Street/WagonWheel', .7, 1.0, {}), ('Street/Sacks0', .8, 1.0, {}), ('Street/RopeCoil', .8, .8, {})],
        dig=[('Street/Crate0', .8, .8, {}), ('Street/Rubble0', .9, .8, {}), ('EggNest', 1.0, .7, dict(Glow='#80e0ff*1')), ('Street/Basket2', .6, 1.0, {}), ('Street/Crate1', .8, .7, {}), ('Street/Barrel', .6, .9, {})])
    big = sets[theme]

    def what(k, r):
        a = [big[(k * 3 + j) % len(big)] for j in range(3)] + [small[(k * 7 + j) % len(small)] for j in range(4)]; return [(m, q, s, dict(kw)) for m, q, s, kw in sorted(a, key=lambda e: -e[1])]
    return what


def pots(R, spots, up=None):
    for k, (x, z) in enumerate(spots):
        R.put('Green/' + ('PotAgave', 'PotCactus', 'PotFlowers0', 'PotBush0', 'PotFlowers1')[k % 5], x, z, k * 73, up=up, scale=1.15, Leaf=LEAF[k % 3], Petal=BLOOM[k % 5], Pot=('#d07848', '#3a9a92', '#e0a040', '#c85a5a')[k % 4])


def moths(R, n, lo, hi, y=(2.4, 4.6), glow='#ffd070*1', seed=0):
    r = np.random.default_rng(seed); [R.air('Starfall/Firefly', r.uniform(lo[0], hi[0]), r.uniform(*y), r.uniform(lo[1], hi[1]), r.uniform(0, 360), 'Flutter', 1.2, Glow=glow) for _ in range(n)]


def lamps(R, spots, kind=0):
    """Lanterns on ropes: (x, z, how high the beam is)."""
    [R.put('HangLamps%d' % kind, x, z, k * 50, up=y, loose=True, name='Sway') for k, (x, z, y) in enumerate(spots)]


# ------------------------------------------------------------------ the shops
def store(L):
    R = place(L, 'Store', Paint='#3a9a92', Fabric='#e8604c'); w = R.w
    R.put('Counter0', -1.7, 10.6, 180, Paint='#c84a3a'); R.put('Counter2', 1.7, 10.6, 180); R.mark('shop', 0, 12.2, 180, dy=0, label='Quickwater General Store', index=3); R.mark('sign', 0, -.26, 0, dy=9.9, text='Quickwater General Store', size=.62)
    [R.wall('GoodsShelf%d' % (k % 4), 'n', x, Glow=('#ffd070*1', '#80e0ff*1')[k % 2]) for k, x in enumerate((-6.6, -4.1, -1.3, 1.3, 4.1))]; [R.wall('GoodsShelf%d' % ((k + 1) % 4), 'w', z) for k, z in enumerate((9.2, 12.2))]; R.wall('HatWall0', 'e', 10.2, .8); R.wall('GoodsShelf2', 'e', 12.8); R.wall('TackWall', 'w', 1.9 + .3, .9, Paint='#c84a3a')
    # round the stove
    R.put('Sight/Stove', -4.3, 6.4, 180, solid=.8); R.mark('hearth', -4.3, 6.9, 180); R.put('RockChair', -5.4, 4.6, 40, Fabric='#e0a040'); R.put('RockChair', -3.1, 4.5, -40, Fabric='#3a9a92'); R.put('Sight/CheckerTable', -4.3, 4.2, 10, scale=.8, solid=.7)
    R.put('ClothBolts', 2.6, 5.2, 90, Paint='#5a6ad0', Fabric='#ffb0c0'); R.put('Sacks', -.4, 7.6, 20); R.put('PickleKeg', -7.4, 7.6, 0, Glow='#a8e060*0.8'); R.put('PickleKeg', -6.6, 8.2, 80, Glow='#ffd070*0.6'); R.put('Starfall/CakeCase', 4.9, 6.2, 270, solid=.9); R.put('DressForm0', 5.6, 2.4, 200); R.put('Room/LibraryLadder', 3.0, 12.9, 180, scale=.72)
    R.rug(.8, 3.4, 2, 90); R.put('Green/Sunflowers0', -7.6, 1.0, 40, scale=.9); [R.put('PaperLights', x, .75, 0, up=.8, scale=.8) for x in (-5.6, 5.6)]
    # the gallery: dry goods, and somewhere to read what's on the tins
    [R.wall('GoodsShelf%d' % k, 'w', z, up=3.6) for k, z in ((1, 3.4), (0, 6.0), (2, 8.8))]; R.put('BarrelSeat', -7.0, 12.8, 130, up=3.6, Fabric='#e8604c'); R.put('Room/TeaTable', -5.4, 12.9, 0, up=3.6); R.put('BarrelSeat', -4.0, 12.8, -130, up=3.6, Fabric='#3a9a92'); [R.wall('GoodsShelf%d' % k, 'n', x, up=3.6) for k, x in ((3, -.6), (0, 2.0), (1, 4.6))]; R.put('Street/Crate0', 6.9, 10.4, 20, up=3.6, scale=.9, solid=.9); R.put('Street/Barrel', 7.6, 12.6, 0, up=3.6, solid=.9); R.put('Luggage0', 7.0, 8.7, 90, up=3.6)
    # it minds itself: a feather duster, a scoop, tins changing places
    R.air('Starfall/BroomSweep', 1.6, 0, 7.4, 30, 'Sweep'); R.air('AirHat0', 4.2, 2.3, 4.0, 20, 'Drift', Paint='#c84a3a'); R.air('AirHat2', 5.4, 2.7, 3.4, -30, 'Drift', Paint='#3a9a92'); [R.air('Street/Jar%d' % (k % 3), -1.0 + 1.1 * k, 2.4 + .3 * (k % 2), 9.4, 40 * k, 'Float', .5, Pot=('#e8604c', '#3a9a92', '#ffd070', '#5a6ad0')[k]) for k in range(4)]; moths(R, 5, (-6, 2), (6, 9))
    lamps(R, ((0, 5.0, 7.0), (-4.6, 3.2, 7.0), (5.0, 9.4, 7.0))); [R.lamp(x, 3.0, z) for x, z in ((-6.6, 12.3), (0, 12.4), (6.6, 12))]; R.lamp(-6.6, 6.2, 7, reach=9); R.lamp(1, 6.2, 12.6, reach=9)
    R.fill(clutter('shop', ('#c84a3a', '#3a9a92')), (-w + .5, .8), (w - .4, 9.2), ways=(([(0, .3), (0, 9)], 1.2), ([(0, 2.4), (7.3, 1.2), (7.3, 3)], 1.0), ([(0, 3.2), (-4.3, 3.2)], .8)), gap=1.08, most=26, seed=1)


def barber(L):
    R = place(L, 'Barber', Paint='#c84a4a', Fabric='#ffe0b0'); w = R.w
    for k, z in enumerate((2.6, 4.9, 7.2)):
        R.wall('BarberShelf', 'e', z, Paint=('#c84a4a', '#3a9a92', '#5a6ad0')[k]); R.put('BarberChair', 5.2, z, 90, Paint=('#c84a4a', '#3a9a92', '#5a6ad0')[k])
    R.mark('mirror', w - .06, 4.9, 90, dy=2.05, w=6.9, h=2.1, group='Barber')
    R.air('BarberPole', -6.6, 2.4, -.7, 0, 'Spin', scale=.9)
    R.put('PoleArm', -6.6, -.7, 0, up=2.4, scale=.9, solid=0)
    # the picture-taker's stage: three painted cloths, and a camera that's never quite ready
    R.wall('Backdrop2', 'n', 0.2, up=.36); R.wall('Backdrop0', 'n', 5.2, up=.36); R.put('Starfall/MoonSeat', .2, 12.4, 180, scale=.62, Paint='#ffd070'); R.mark('seat', .2, 12.2, 180, h=.52); R.put('GreatCactus1', 7.0, 12.9, 0, scale=.6); R.put('HideSofa1', 5.2, 12.3, 180, Fabric='#e0a040'); R.put('OldCamera', .4, 7.4, 0, Fabric='#3a3a4a'); R.put('OldCamera', 3.4, 9.4, 40, Fabric='#7a3a4a'); R.put('CutOut1', -1.2, 9.2, 200)
    # the dark room under the loft
    R.wall('DarkTable', 'n', -5.4, Glow='#ff5040*1'); R.wall('DarkTable', 'w', 11.2, Glow='#ff5040*1'); R.lamp(-5.2, 2.6, 11.2, '#ff4030', 7, 1.3); [R.put('PaperLine', -5.2, z, 0, up=3.0, loose=True, name='Sway', scale=.8) for z in (10.2, 12.0)]
    # waiting: down here and up there
    R.rug(-2.4, 4.6, 0, 90, 1.1); R.put('HideSofa0', -4.9, 4.4, 90, Paint='#3a9a92'); R.put('WagonTable', -2.6, 4.4, 10, scale=.8); R.put('BarrelSeat', -2.4, 6.4, 190, Fabric='#c84a4a'); R.put('BarrelSeat', -2.4, 2.3, 0, Fabric='#5a6ad0')
    R.lounge(-5.2, 11.4, 90, up=3.5, rug=1, sides=(1, 0), Paint='#c84a4a'); R.wall('WantedWall1', 'n', -5.0, .6, up=3.5); R.put('Starfall/BookTower1', -3.2, 13.2, 0, up=3.5, scale=.45); R.wall('Starfall/Poster2', 'w', 9.3, 1.6, up=3.5, Glow='#ffd070*1')
    # scissors, combs and razors that cut by themselves; pictures that move about
    R.air('Starfall/BrushAir', 5.0, 1.9, 4.6, 80, 'Paint', Paint='#c84a4a'); R.air('Starfall/BrushAir', 5.2, 1.8, 7.0, 100, 'Knit', Paint='#ffd070'); R.air('Starfall/PourPot', 6.3, 1.7, 5.8, 90, 'Pour', Paint='#5a6ad0'); [R.air('AirHat%d' % k, -1.0 + k * 1.3, 3.2 + .3 * k, 6.0 + k, 40 * k, 'Drift') for k in range(3)]; R.air('Starfall/BroomSweep', 1.4, 0, 3.4, 0, 'Sweep')
    R.put('Starfall/HatStand', -6.9, 1.2, 40); R.mark('sign', 0, -.31, 0, dy=8.4, text='The Looking Glass', size=.55); [R.lamp(x, 3.4, z) for x, z in ((3.8, 3.4), (3.8, 7.4), (-2.6, 4.4), (1.2, 11.2), (5.6, 11.6))]; R.lamp(-5.0, 6.1, 11.2, reach=9); lamps(R, ((-2.6, 4.4, 7.0), (2.0, 7.6, 7.0)))
    R.fill(clutter('cosy', ('#c84a4a', '#3a9a92')), (-w + .5, .8), (w - .6, 9.4), ways=(([(-4.6, .3), (-1.0, 3), (.8, 9.8)], .9), ([(-4.6, .8), (-6.9, 1.6), (-6.9, 3)], .9), ([(3.7, 2), (3.7, 8.6)], .7)), gap=1.08, most=22, seed=2)


def saddler(L):
    R = place(L, 'Saddler', Paint='#c84a3a', Fabric='#e0b060'); w = R.w
    R.put('Counter1', 4.6, 9.4, 180, Paint='#7a4a30'); R.mark('shop', 4.6, 11.2, 180, label='Saddler & Outfitter', index=0); R.mark('sign', 0, -.31, 0, dy=7.95, text='Saddler & Outfitter', size=.56); R.wall('GoodsShelf1', 'n', 3.2); R.wall('GoodsShelf1', 'n', 5.8); R.wall('HatWall0', 'e', 12.0, .8, Paint='#3a9a92')
    [R.put('SaddleRack', x, z, a, Paint=p) for x, z, a, p in ((-6.1, 2.2, 60, '#c84a3a'), (-6.2, 5.2, 90, '#3a9a92'), (-6.1, 8.2, 120, '#5a6ad0'))]; [R.wall('TackWall', 'w', z, .9, Paint=p) for z, p in ((3.7, '#c84a3a'), (6.8, '#e0a030'))]
    # to be measured: a step, a glass, three dummies in what you could be wearing
    R.put('DressForm0', -4.6, 7.4, 150); R.put('DressForm1', -2.6, 8.4, 180, Fabric='#ff9ac8'); R.put('DressForm2', -.5, 7.4, 210); R.mark('mirror', -w + .09, 12.4, 270, dy=1.95, w=2.4, h=3.0, group='Saddler'); R.put('Starfall/MirrorBig1', -w + .12, 12.4, 90, up=2.0, scale=.9, solid=.5)
    R.put('ClothBolts', .8, 12.0, 0, Paint='#c84a3a', Fabric='#5a6ad0'); R.wall('HatWall1', 'n', -2.4, .7); R.wall('HatWall0', 'n', -5.4, .7, Paint='#8a5cf0'); R.put('Room/Trunk', -4.6, 12.6, 200, solid=.9); R.rug(1.6, 3.0, 0, 10)
    R.put('HideSofa1', 2.2, 4.4, 200, Paint='#3a9a92'); R.put('BarrelSeat', 3.6, 2.6, -80, Fabric='#c84a3a')
    # up in the loft: hats, a fire of sorts, a workbench
    R.lounge(4.4, 9.4, 270, up=3.5, rug=0, sides=(0, 1), Paint='#e0a030'); R.wall('HatWall1', 'e', 12.2, .9, up=3.5); R.wall('HatWall0', 'n', 2.4, .9, up=3.5, Paint='#ff9ac8'); R.wall('HatWall1', 'n', -1.0, .9, up=3.5); R.put('SaddleRack', -3.6, 12.3, 90, up=3.5, Paint='#e0a030'); R.put('DigBench', -6.0, 12.6, 180, up=3.5); R.put('Sight/Stove', 6.6, 8.0, 270, up=3.5, scale=.9, solid=.8)
    R.air('AirHat0', -2.6, 2.9, 5.2, 0, 'Drift'); R.air('AirHat1', -1.4, 3.5, 6.4, 90, 'Drift'); R.air('Starfall/KnitAir', .8, 1.6, 11.4, 180, 'Knit', Paint='#c84a3a'); R.air('RopeDance', -4.4, 0, 1.4, 30, 'Dance'); R.air('ShoeRing', 3.0, 2.8, 7.4, 20, 'Juggle'); moths(R, 5, (-6, 2), (3, 9), seed=3)
    lamps(R, ((-2.6, 5.4, 7.0), (4.2, 8.0, 7.0))); [R.lamp(x, 3.0, z) for x, z in ((4.8, 11.8), (-3.6, 12.2), (3.4, 3.4), (-5.6, 5.2))]; R.lamp(4, 6.0, 10.6, reach=9)
    R.fill(clutter('shop', ('#c84a3a', '#e0b060')), (-w + .5, .8), (w - .4, 9.4), ways=(([(0, .3), (0, 3), (4.4, 5.0), (4.4, 8.6)], 1.0), ([(0, 1.4), (6.5, .7), (6.5, 2)], .9), ([(-2.6, 3), (-2.6, 5.4)], 1.4)), gap=1.08, most=22, seed=3)


def wandsmith(L):
    R = place(L, 'Wand', Paint='#5a48b0', Fabric='#c8a0ff', Glow='#ffe080*1', Crystal='#80d0ff*0.7'); w = R.w
    R.put('CrystalKiln', 1.6, 8.9, 180, Glow='#ff8ad0*1', Adobe='AdobeRust'); R.put('WandLathe', .2, 6.6, 20); R.put('Starfall/Cauldron', 3.1, 6.7, 0, scale=.9, solid=.8, Glow='#80ffd0*1')
    R.put('Counter1', -3.8, 11.0, 110, Crystal='#ffd070*0.8'); R.mark('shop', -5.0, 11.4, 110, label='Wandsmith', index=1); R.mark('sign', 0, -.31, 0, dy=8.05, text='Wandsmith', size=.6); [R.wall('WandWall%d' % (k % 2), 'n', x, Glow=g) for k, (x, g) in enumerate(((-3.4, '#ffe080*1'), (-.6, '#80e0ff*1'), (2.2, '#ff9ae0*1'), (5.0, '#a8ffb0*1')))]; R.wall('WandWall1', 'e', 11.8, Glow='#ffe080*1'); R.wall('WandWall0', 'w', 12.4, Glow='#c0a0ff*1')
    [R.put('WandTree', x, z, k * 80, scale=s, Leaf=l, Glow=g) for k, (x, z, s, l, g) in enumerate(((-5.4, 1.4, 1.1, '#8a6ad0', '#ffe080*1'), (5.8, 1.5, 1.25, '#5aa878', '#ff9ae0*1'), (6.0, 4.0, .95, '#d07aa8', '#80e0ff*1')))]
    R.put('GemCase', .6, 1.8, 0); R.rug(-1.6, 3.8, 1, 0, 1.1); R.put('BarrelSeat', -1.0, 4.4, 200, Fabric='#8a5cf0')
    # the gallery: more boxes, and the seat in the round window
    [R.wall('WandWall%d' % (k % 2), 'n', x, up=3.4, Glow=('#ff9ae0*1', '#ffe080*1')[k % 2]) for k, x in enumerate((-4.6, -1.8, 1.0, 3.8))]; [R.wall('WandWall%d' % (k % 2), 'e', z, up=3.4) for k, z in enumerate((7.0, 9.8))]; R.put('Banquette', 0, .42, 0, up=3.4, Adobe='AdobeWhite', Paint='#5a48b0'); R.put('Starfall/ScopeSmall', 2.4, 1.6, 200, up=3.4, solid=.7); R.put('CushionPile1', 5.6, 2.0, 230, up=3.4, Paint='#8a5cf0'); R.put('Starfall/GlobeBig', -3.0, 1.3, 0, up=3.4, scale=.7, solid=.7)
    # sparks: wands trying themselves out
    for k in range(9):
        a = k * math.tau / 9; R.air('LooseWand', 1.6 + 2.5 * math.cos(a), 3.0 + .5 * math.sin(a * 3), 8.0 + 2.5 * math.sin(a), math.degrees(a), 'Float', Glow=('#ffe080*1', '#ff9ae0*1', '#80e0ff*1', '#a8ffb0*1')[k % 4])
    moths(R, 9, (-5, 2), (5, 12), (2.6, 6.2), '#c8a0ff*1', 4)
    R.lamp(1.6, 1.6, 6.9, '#ff90d0', 8, 1.2); [R.lamp(x, 3.0, z, '#c8a8ff') for x, z in ((-4.6, 8.6), (0, 12.4), (5.2, 12.0), (4.6, 2.6), (-3.6, 2.4))]; [R.lamp(x, 6.0, z, WARM, 9) for x, z in ((-1, 12.6), (6, 8), (0, 1.8))]
    R.fill(clutter('shop', ('#5a48b0', '#ffd070')), (-w + .5, .8), (w - .5, 12), ok=lambda x, z: math.hypot(x - 1.6, z - 8) > 4.0, ways=(([(-3.4, .3), (-3.2, 6), (-3.4, 9.6)], .9), ([(-3.4, 2.6), (-6, 3.6), (-6, 5)], .9), ([(-3, 8), (-1, 8)], .9)), gap=1.08, most=21, seed=4)


def assay(L):
    R = place(L, 'Assay', Paint='#3a7a5a', Fabric='#c8a040', Crystal='#66d0ff*0.6'); w = R.w
    R.put('BigScales', 0, 5.2, 0, scale=1.05, Glow='#fff0c0*1'); R.put('Teller', 3.6, 9.4, 180); R.mark('shop', 3.6, 11.2, 180, label='Assay Office', index=2); R.mark('sign', 0, -1.64, 0, dy=7.36, text='Assay Office', size=.32); R.put('Counter1', 6.0, 11.6, 270); R.wall('OreShelf', 'n', 1.0); R.wall('OreShelf', 'n', 3.4, Crystal='#ff8ad0*0.6'); R.wall('GoodsShelf0', 'n', 5.8)
    # the strong room, down its steps
    R.wall('VaultDoor', 'n', -4.4, off=.10); R.put('Safe', -6.3, 11.6, 120); R.put('Safe', -2.5, 11.7, 250, scale=.9); [R.put('Sight/GoldPile', x, z, a, scale=s) for x, z, a, s in ((-6.2, 13.1, 0, .8), (-2.4, 13.2, 60, .7))]; R.lamp(-4.4, 1.6, 12, '#ffd060', 7, 1.2)
    [R.put('GemCase', x, z, a, Crystal=c, Glow=g) for x, z, a, c, g in ((-5.2, 3.0, 90, '#66d0ff*0.6', '#ffd070*1'), (-5.2, 6.2, 90, '#ff8ad0*0.6', '#a8ffb0*1'), (4.8, 3.4, 270, '#a8ffb0*0.6', '#ff9ae0*1'))]; R.wall('OreShelf', 'w', 1.6, .4); R.wall('OreShelf', 'w', 4.6, .4, Crystal='#ffd070*0.6')
    R.put('HideSofa1', 2.6, 1.9, 0); R.put('HideSofa1', -2.6, 1.9, 0, Paint='#e0a030'); [R.put('Green/PotAgave', x, 1.0, 0, scale=1.3, Leaf='#7aa858', Pot='#3a7a5a') for x in (-1.5, 1.5)]
    # the assayer's own loft
    R.put('MarshalDesk', -3.8, 11.2, 180, up=3.5); R.put('Room/SideChair', -3.8, 12.4, 180, up=3.5, Paint='#3a7a5a'); R.wall('OreShelf', 'n', -.8, .3, up=3.5); R.wall('Room/BookShelf0', 'n', 2.2, up=3.5); R.wall('Room/BookShelf1', 'n', 4.2, up=3.5); R.put('BarrelSeat', 3.0, 10.6, 60, up=3.5, Fabric='#3a7a5a'); R.put('Room/TeaTable', 4.4, 11.0, 0, up=3.5); R.rug(-3.8, 11.0, 0, 0, up=3.5); R.put('Starfall/GlobeBig', -6.3, 12.6, 0, up=3.5, scale=.8, solid=.7)
    # weights that won't stay on the shelf, gold that counts itself
    [R.air('CoinAir', 3.2 + .9 * math.cos(a), 2.6 + .3 * math.sin(2 * a), 7.9 + .5 * math.sin(a), math.degrees(a), 'Float') for a in np.linspace(0, math.tau, 7)[:-1]]; [R.air('GemAir%d' % (k % 3), -5.2 + .3 * k, 2.0 + .3 * (k % 3), 2.4 + .8 * k, 40 * k, 'Float') for k in range(6)]; R.air('Starfall/QuillAir', 5.2, 1.6, 9.3, 180, 'Write'); moths(R, 4, (-5, 2), (5, 9), glow='#fff0a0*1', seed=5)
    lamps(R, ((-3.4, 4.6, 7.0), (3.4, 4.6, 7.0)), 1); [R.lamp(x, 3.2, z) for x, z in ((0, 5.6), (4.6, 11.8), (0, 1.8))]; R.lamp(-1, 6.0, 11.4, reach=10)
    R.fill(clutter('shop', ('#3a7a5a', '#ffd070')), (-w + .5, .8), (w - .4, 8.6), ways=(([(0, .3), (0, 3), (2.4, 5.4), (3.6, 8.4)], 1.0), ([(0, 3), (-2.6, 5), (-4.2, 9)], 1.0), ([(2.4, 2), (5.9, 1.4), (5.9, 3)], .9)), gap=1.08, most=20, seed=5)


def marshal(L):
    R = place(L, 'Marshal', Paint='#c84a3a', Fabric='#e0b060', Cloth='Blanket'); w = R.w
    R.mark('sign', -1.0, -.33, 0, dy=8.55, text='Marshal', size=.62)
    R.put('MarshalDesk', -6.4, 11.0, 180); R.put('Room/ArmChair', -6.4, 12.4, 180, solid=.8); R.mark('seat', -6.4, 12.3, 180, h=.5); R.wall('WantedWall0', 'n', -6.4, 1.2); R.wall('WantedWall1', 'w', 11.2, 1.2); R.wall('WantedWall0', 'w', 4.8, 1.2); R.wall('Sight/KeyRack', 'n', -1.6, 1.3, scale=.42)
    # the pit by the stove
    R.put('Sight/Stove', .3, 9.0, 180, solid=.8); R.mark('hearth', .3, 9.4, 180); R.put('HideSofa1', -1.1, 7.4, 70, Paint='#3a5a8a'); R.put('HideSofa1', 1.7, 7.4, -70); R.put('WagonTable', .3, 6.9, 0, scale=.62)
    # two cells with their doors open: anyone may be arrested, for the picture
    [R.put('CellBars', 6.9, z, a, solid=True) for z, a in ((4.85, 180),)]
    for z, p in ((5.9, 0), (10.4, 1)):
        R.put('Cot', 7.9, z + .8, 180, Cloth='Blanket'); R.put('Room/Stool', 5.6, z + 2.2, 0); R.put('Street/Jar1', 8.8, z + 2.2, 0, scale=.6, Pot='#d07848')
    R.put('CellBars', 4.55, 7.3, 90, solid=True); R.put('CellBars', 4.55, 11.7, 90, solid=True); R.lamp(7, 2.4, 7.2, LAMP, 6, 1.0); R.lamp(7, 2.4, 12, LAMP, 6, 1.0)
    # the front: a bench of the waiting, and the deputies' board
    R.put('PlankBench', -7.6, 2.4, 90); R.put('PlankTable2', -5.0, 3.0, 90, scale=.85); R.put('PlankBench', -3.6, 3.0, 270, scale=.85); R.put('Starfall/HatStand', 2.6, 1.0, 40); R.put('Checkpoint1', 5.9, 1.2, 0, scale=.8, Glow='#ff4030*1'); R.rug(-1.2, 3.4, 2, 90)
    # the bunks over the cells
    R.put('Bunks', 6.8, 12.7, 0, up=3.3); R.put('Bunks', 6.8, 8.0, 180, up=3.3); R.put('PlankTable2', 6.6, 10.4, 0, up=3.3, scale=.7); [R.put('Room/Stool', x, z, 0, up=3.3) for x, z in ((5.6, 9.6), (7.4, 9.6), (6.6, 11.2))]; R.put('GuitarRack', 8.6, 5.9, 270, up=3.3, scale=.9); R.lamp(6.6, 5.9, 10.2, LAMP, 9, 1.1)
    R.air('BadgeAir', -6.4, 2.5, 10.4, 0, 'Spin'); R.air('Starfall/QuillAir', -5.6, 1.7, 10.9, 200, 'Write'); R.air('RopeDance', 2.6, 0, 3.0, 0, 'Dance'); R.air('AirHat1', -4.4, 2.6, 6.6, 0, 'Drift'); R.air('CardFlock', -4.6, 2.6, 3.4, 60, 'Flock', .6); moths(R, 4, (-7, 2), (3, 9), seed=6)
    lamps(R, ((-5.4, 6.4, 7.0), (.4, 4.0, 7.0))); [R.lamp(x, 3.0, z) for x, z in ((-6.2, 10.0), (-6, 3), (.3, 7.4), (2.4, 2.0))]
    R.fill(clutter('shop', ('#3a5a8a', '#ffd070')), (-w + .5, .8), (2.4, 13.4), ok=lambda x, z: not (-2.4 < x < 3 and 5 < z < 10.2), ways=(([(-1.2, .3), (.3, 5)], 1.0), ([(-1.2, 3), (-6, 7.6), (-6.4, 9.6)], .9), ([(2.4, 5), (3.6, 11), (3.6, 13.6)], .8), ([(-1, 2), (6, 3.4)], .8)), gap=1.08, most=22, seed=6)


# ------------------------------------------------------------------ the east bank
def barn(L):
    R = place(L, 'Barn', Paint='#c0503c', Fabric='#e0b060', Wood='Timber'); w = R.w
    R.put('Sight/Stagecoach', -.2, 6.6, 12, solid=.8, Glow='#ffd070*1'); R.mark('sign', 0, -.31, 0, dy=8.7, text='Livery & Practice Yard', size=.6)
    for q in (-1, 1):                           # the stalls: one has hay in it, one a hot tub's worth of blankets, one somebody asleep
        for k, z in enumerate((4.4, 7.2, 10.0, 12.8)):
            R.wall('TackWall', 'w' if q < 0 else 'e', z, 1.6, scale=.72, Paint=('#c84a3a', '#3a9a92', '#e0a030', '#5a6ad0')[k])
        R.put('HayMound1', q * 11.0, 4.4, 40 * q, scale=.9); R.put('CushionPile0', q * 11.0, 7.2, q * -90, Paint='#c84a3a', Fabric='#e0a030'); R.put('HideSofa0', q * 11.9, 10.0, q * -90, Paint='#3a9a92'); R.put('Street/Hay', q * 11.4, 12.9, 90, scale=.9, solid=.8); R.put('Room/TeaTable', q * 10.0, 10.0, 0)
        R.put('HayMound0', q * 11.2, 5.2, 30, up=3.5, scale=.9); R.put('HayMound1', q * 9.4, 7.2, 90, up=3.5); R.put('Street/Hay', q * 11.6, 8.4, 0, up=3.5, solid=.9); R.put('Street/Hay', q * 11.6, 8.4, 20, up=4.5, scale=.9); R.put('CushionPile1', q * 9.6, 9.8, q * -60, up=3.5, Paint='#5a6ad0'); R.put('Bunks', q * 11.4, 11.6, 90, up=3.5); R.put('LampCrook', q * 8.0, 1.6, 90 - 90 * q)
    # the barn-dance end: a stage, a band that plays itself, benches of hay
    R.put('GuitarRack', -3.0, 13.3, 180, Paint='#c84a3a'); R.put('TubDrums', .2, 12.9, 180); R.put('Sight/Piano', 3.2, 13.0, 180, scale=.9, solid=.9); R.put('SingHorn', -1.2, 11.6, 180, Glow='#ffd070*1'); R.air('BandAir1', -2.2, 2.4, 11.8, 160, 'Float', Glow='#80e0ff*1'); R.air('BandAir0', 1.6, 2.5, 11.7, 200, 'Float', Glow='#80e0ff*1'); R.air('BandAir3', 3.3, 2.2, 11.8, 210, 'Knit', Glow='#ffd070*1')
    R.mark('bronco', 4.6, 2.6, 200, paint='#c84a3a'); [R.put('Street/Hay', x, z, a, scale=.8, solid=.8) for x, z, a in ((-3.4, 10.2 - .4, 0), (3.4, 10.2 - .4, 0))]; [R.mark('seat', x + d, 9.8, 0, h=1.2 * .8 - .1) for x in (-3.4, 3.4) for d in (-.5, .5)]
    R.put('SaddleRack', -4.6, 2.2, 70, Paint='#e0a030'); R.put('Sight/Trough', -5.6, 1.0, 0, solid=.9, scale=.9); [R.put('DeckChair', x, 12.9, 180, up=3.5) for x in (-3.4, -1.8, 1.8, 3.4)]; R.put('PaperLights', 0, 12.6, 0, up=3.5)
    R.air('Starfall/BroomSweep', -2.6, 0, 3.6, 0, 'Sweep'); R.air('ShoeRing', 5.4, 2.6, 8.4, 60, 'Juggle'); R.air('RopeDance', -5.4, 0, 8.2, 0, 'Dance'); R.air('Roller', 1.2, .45, 1.6, 90, 'Drift', .8); moths(R, 10, (-10, 2), (10, 12), (2.6, 6.4), seed=7)
    [R.put('PepperLights', x, z, 0, up=6.6, loose=True, name='Sway', scale=1.6, Glow=('#ff9a50*1', '#ffd070*1', '#ff7a7a*1')[k % 3]) for k, (x, z) in enumerate(((-4.6, 5), (0, 5), (4.6, 5), (-4.6, 9), (0, 9), (4.6, 9)))]; lamps(R, ((0, 3.0, 6.6), (0, 10.4, 6.6)), 1); [R.lamp(q * 10.6, y, z, LAMP, 9, 1.1) for q in (-1, 1) for y, z in ((2.6, 6), (2.6, 11.4), (6.0, 8))]; R.lamp(0, 3.6, 12.2, WARM, 10, 1.3); R.lamp(0, 4.6, 6, WARM, 13, 1.0)
    R.fill(clutter('barn', ('#c84a3a', '#e0b060')), (-w + .6, .8), (w - .6, 11), ways=(([(0, .3), (0, 2.6), (2.6, 6), (0, 10.4)], 1.1), ([(0, 2.6), (-3, 6), (0, 10.4)], .9), ([(-6.5, 3.2), (-6.5, 5)], .9), ([(6.5, 3.2), (6.5, 5)], .9), ([(-9.4, .4), (-8.6, 2.4), (-8.4, 13)], .8), ([(8.4, 2), (8.4, 13)], .8)), gap=1.08, most=28, seed=7)


def games(L):
    R = place(L, 'Games', Paint='#3aa06a', Fabric='#3a9a72', Glow='#ffd060*1'); w = R.w
    R.put('Billiards', -2.2, 5.0, 0, Fabric='#3a9a72'); R.put('Billiards', 2.2, 5.0, 0, Fabric='#8a4ac0'); R.put('Sight/CardTable', -2.4, 8.6, 0, scale=.72, solid=.7); R.put('Sight/Roulette', 2.4, 8.9, 180, scale=.8, solid=.8); [R.mark('seat', -2.4 + 1.55 * math.sin(a), 8.6 + 1.55 * math.cos(a), math.degrees(a) + 180, h=.5) for a in np.linspace(0, math.tau, 7)[:-1]]
    R.mark('sign', 0, -.31, 0, dy=7.6, text='The Sidewinder', size=.72)
    R.wall('TargetRange', 'n', -7.6, Paint='#c84a3a', Fabric='#e8604c'); R.mark('gallery', -7.6, 13.6, 180); R.wall('TargetRange', 'n', 7.6, Paint='#5a6ad0', Fabric='#ffd070'); R.wall('PrizeWall', 'n', 0, .5, Paint='#c84a3a'); R.put('Counter2', 0, 12.3, 180)
    for k, z in enumerate((3.2, 4.8, 6.4)):     # along the left: machines; along the right: what they won't let you win
        R.wall('Sight/SlotMachine', 'e', z, solid=.9, Glow='#ffd060*1'); R.wall('Starfall/Pinball', 'e', z + 4.6, solid=.9, Paint=('#c84a3a', '#5a6ad0', '#e0a030')[k], Glow='#ffd060*1')
    R.wall('Fortune', 'w', 11.0 - .2, Fabric='#8a5cf0', Paint='#c84a3a', Glow='#80ffd0*1', off=.5); R.mark('fortune', -w + 1.0, 10.8, 90); R.wall('Starfall/DartBoard', 'w', 7.6, 1.75, off=.04); R.mark('darts', -w + .06, 7.6, 90, dy=1.75); R.put('Starfall/FourBoard', -7.6, 5.6, 40, scale=.92, solid=.6); R.mark('fours', -7.6, 5.6, 40); R.mark('dice', 7.8, 3.6, 0); R.put('Starfall/ChessTable', 7.8, 3.6, 0, solid=.7); [R.put('Room/Stool', 7.8 + 1.1 * math.sin(a), 3.6 + 1.1 * math.cos(a), 0) for a in (.4, 2.5, 4.6)]
    R.put('HornBox', 5.2, 1.2, 0, Paint='#c84a3a'); R.put('HornBox', -5.2, 1.2, 0, Paint='#5a6ad0')
    # the bar in the loft
    [R.put('Sight/BarFront', x, 12.0, 180, up=3.5, solid=.95) for x in (-1.1, 1.1)]; R.wall('Sight/BarBack', 'n', 0, up=3.5, solid=.95, Glow='#80ffd0*1'); R.mark('bell', 1.7, 12.0, 180, up=4.8); [R.mark('mug', x, 12.0, 0, up=4.8) for x in (-1.4, -.6, .4)]
    for q in (-1, 1):
        R.lounge(q * 8.0, 11.6, -90 * q, up=3.5, rug=0, sides=(1, 1), Paint=('#c84a3a', '#5a6ad0')[q > 0])
        R.put('SaddleStool', q * 2.9, 12.3, -90 * q, up=3.5, Paint='#c84a3a'); R.put('SaddleStool', q * 4.0, 12.6, -90 * q, up=3.5, Paint='#e0a030')
    # cards that deal themselves, dice in the air, a ball that won't be potted
    R.air('CardFlock', -2.4, 2.8, 8.6, 0, 'Flock', .8); R.air('CardFlock', 4.6, 4.4, 6.0, 120, 'Flock'); R.air('ShoeRing', 7.6, 3.0, 8.6, 90, 'Juggle'); [R.air('DiceAir', -1.0 + k, 2.6 + .3 * (k % 2), 6.8, 50 * k, 'Float', Paint=('#c84a3a', '#ffffff', '#5a6ad0')[k]) for k in range(3)]; moths(R, 6, (-8, 2), (8, 12), (3, 6), '#80ffd0*1', 8)
    lamps(R, ((-2.2, 5.0, 5.6), (2.2, 5.0, 5.6), (-2.4, 8.6, 5.6), (2.4, 8.9, 5.6)), 1); [R.lamp(x, 3.0, z, c) for x, z, c in ((-8.6, 5, '#ff9ad0'), (8.6, 5, '#80e0ff'), (-7.6, 11.6, WARM), (7.6, 11.6, WARM), (0, 11.6, '#80ffd0'))]; [R.lamp(x, 6.0, 12.4, WARM, 9) for x in (-7, 0, 7)]
    R.fill(clutter('cosy', ('#c84a3a', '#5a6ad0')), (-w + .6, .8), (w - .6, 11.4), ok=lambda x, z: abs(x) > 5.9 or z < 2.4, ways=(([(0, .3), (0, 3)], 1.7), ([(-5.6, 2.4), (-6.4, 4), (-6.6, 12)], .8), ([(6.4, 2.4), (6.6, 12)], .8), ([(-9.9, 1.2), (-9.9, 3)], .8), ([(9.9, 1.2), (9.9, 3)], .8), ([(-9, 1.4), (9, 1.4)], .8)), gap=1.08, most=20, seed=8)


def fossil(L):
    R = place(L, 'Fossil', Paint='#c87a40', Fabric='#e0c890', Glow='#70e0ff*1'); w = R.w
    R.put('GreatBones', -.2, 7.3, 0, up=-1.0, scale=.98, solid=None); R.lamp(6.6, 1.6, 7.6, GHOST, 7, 1.4); [R.lamp(x, .2, 7.4, GHOST, 7, 1.0) for x in (-5, -1, 3)]; R.mark('sign', 0, -.32, 0, dy=7.4, text='The Bone Room', size=.62)
    [R.put('EggNest', x, z, a, up=-1.0, scale=.9) for x, z, a in ((-7.0, 6.2, 0), (6.6, 9.6, 80))]; R.put('DigBench', 7.4, 5.9, 200, up=-1.0, scale=.85); R.put('Room/LibraryLadder', -2.6, 5.0, 0, up=-1.0, scale=.7); [R.put('Street/Basket%d' % k, x, z, 0, up=-1.0) for k, x, z in ((1, 2.8, 4.9), (3, 3.6, 9.8), (0, -4.6, 10.0))]
    [R.put('FossilSlab%d' % (k % 3), x, z, a) for k, (x, z, a) in enumerate(((-12.4, 3.6, 90), (-12.4, 9.8, 90), (12.4, 3.6, 270), (12.4, 9.8, 270), (-5.6, 1.4, 0), (5.6, 1.4, 0)))]; R.wall('FossilSlab0', 'n', 0, up=.3, scale=1.3)
    [R.put('GemCase', x, 2.2, 0, Crystal='#ffd070*0.6') for x in (-9.0, 9.0)]; R.put('PlankBench', -3.0, 2.2, 0); R.put('PlankBench', 3.0, 2.2, 0)
    for q in (-1, 1):                           # the lofts: a reading room, and a place to lie and look at it
        [R.wall('BookNiche%d' % (k % 3), 'w' if q < 0 else 'e', z, up=3.5, Rock2='CutStone') for k, z in enumerate((3.2, 6.2 + 2.8, 12.0))]; R.put('CushionPile0', q * 12.0, 5.8, -90 * q, up=3.5, Paint='#c87a40', Fabric='#e0c890'); R.put('BarrelSeat', q * 11.8, 10.6 - .1, q * 120, up=3.5, Fabric='#c87a40')
        R.wall('FossilSlab%d' % (1 + (q > 0)), 'n', q * 11.8 - q * 0, up=3.5); R.put('RockChair', q * 11.8, 1.9, 0, up=3.5)
    # it isn't all asleep: small bones trotting about, a ghost of a fish
    [R.air('GhostFish%d' % (k % 3), -6 + 3.0 * k, 4.6 + .4 * (k % 2), 7.6, 90 if k % 2 else 270, 'School', .9, Glow='#1c94c0*0.6') for k in range(5)]; R.air('Starfall/BrushAir', 6.6, 1.2, 6.6, 0, 'Paint', Paint='#c87a40'); R.air('Starfall/QuillAir', 7.6, .6, 5.8, 200, 'Write'); moths(R, 8, (-11, 2), (11, 12), (2.2, 6), '#a0f0ff*1', 9)
    lamps(R, ((-6.4, 3.0, 7.0), (6.4, 3.0, 7.0), (0, 12.4, 7.0)), 1); [R.lamp(q * 12, y, z, WARM, 8, 1.1) for q in (-1, 1) for y, z in ((2.6, 4), (2.6, 11), (6.0, 7.5))]; [R.lamp(x, 3.0, 1.8, WARM, 8) for x in (-6, 0, 6)]
    R.fill(clutter('dig', ('#c87a40', '#e0c890')), (-w + .6, .9), (w - .6, 13.4), ok=lambda x, z: R.F.y(x, z) >= 0, ways=(([(0, .3), (0, 2.8)], 1.6), ([(-12, 2.6), (0, 2.8), (12, 2.6)], .8), ([(-11.2, 2), (-11.2, 12.9), (-4, 13.1)], .9), ([(11.4, 2), (11.4, 12.9), (4, 13.1)], .9)), gap=1.08, most=26, seed=9)


def wardrobe(L):
    R = place(L, 'Wardrobe', Paint='#e07aa8', Fabric='#fff0f4', Glow='#ffe0a0*1'); w = R.w
    R.wall('StarGlass', 'n', 0, 2.35, off=.10); R.mark('mirror', 0, 13.84, 0, up=.30 + 2.35, w=3.2, h=4.0, group='Wardrobe'); R.mark('sign', 0, -.32, 0, dy=8.4, text='The Silver Spur Wardrobe', size=.5)
    for q in (-1, 1):
        [R.put('CostumeRail%d' % k, q * 3.0, z, 90, Paint=p) for k, z, p in ((0, 4.6, '#e07aa8'), (1, 7.4, '#5a6ad0'))]; R.put('CostumeRail2', q * 7.4, 11.6, 90, Paint='#3a9a92'); R.put('DressForm%d' % (1 if q < 0 else 0), q * 6.6, 3.4, 180, Fabric=('#ff9ac8', '#ffd070')[q > 0]); R.put('DressForm2', q * 3.6, 1.8, 180); R.put('WigTable%d' % (q > 0), q * 6.2, 12.9, 0)
        R.wall('BarberShelf', 'w' if q < 0 else 'e', 7.6 + .3, scale=.95); R.put('Room/Stool', q * 7.6, 7.6, 0); R.put('Starfall/Divider%d' % (q > 0), q * 6.4, 5.4, 90, solid=.8, Paint='#e07aa8')
        # lofts: hats, masks and a place to sew
        [R.wall('HatWall%d' % (k % 2), 'n' if k < 1 else ('w' if q < 0 else 'e'), v, .8, up=3.4, Paint=p) for k, v, p in ((0, q * 7.0, '#5a6ad0'), (1, 11.4, '#ff9ac8'))]; R.put('BarrelSeat', q * 6.4, 10.6, 40 * q, up=3.4, Fabric='#e07aa8'); R.put('DressForm1', q * 8.2, 13.0, 200, up=3.4, Fabric=('#c8a0ff', '#80e0c0')[q > 0])
    R.mark('mirror', -w + .06, 7.9, 270, dy=1.95, w=2.0, h=1.6, group='Wardrobe'); R.mark('mirror', w - .06, 7.9, 90, dy=1.95, w=2.0, h=1.6, group='Wardrobe')
    # needles, tape, a shirt that dances with its trousers
    R.air('Starfall/KnitAir', -4.6, 1.9, 2.6, 20, 'Knit', Paint='#ff9ac8'); R.air('Starfall/BrushAir', 6.2, 1.9, 9.0, 0, 'Paint', Paint='#ffd070'); [R.air('AirHat%d' % k, -1.6 + 1.6 * k, 3.6 + .3 * (k % 2), 6.0 + k * .6, 60 * k, 'Drift', Paint='#e07aa8') for k in range(3)]; R.air('Starfall/BroomSweep', 1.9, 0, 2.6, 30, 'Sweep'); moths(R, 7, (-7, 2), (7, 12), (2.6, 6), '#ffb0e0*1', 10)
    lamps(R, ((0, 5.4, 7.0),), 1); [R.put('Starfall/Festoon', 0, z, 0, up=6.3, scale=1.5, Glow='#ffe0a0*1', Paint='#e07aa8') for z in (3.4, 9.4)]; [R.lamp(x, 3.0, z, '#ffd8b0') for x, z in ((-6.8, 4), (6.8, 4), (-7, 11.6), (7, 11.6), (0, 8.4), (0, 3))]; [R.lamp(q * 7, 5.8, 11.6, WARM, 8) for q in (-1, 1)]
    R.fill(clutter('cosy', ('#e07aa8', '#5a6ad0')), (-w + .6, .9), (w - .6, 13), ok=lambda x, z: not (abs(x) < 1.8 and z > 3) and not (abs(x) < 4.8 and z > 9.8), ways=(([(0, .3), (0, 4)], 1.6), ([(-1.9, 3), (-1.9, 10)], .7), ([(1.9, 3), (1.9, 10)], .7), ([(-8.4, 1.4), (-8.4, 4)], .8), ([(8.4, 1.4), (8.4, 4)], .8), ([(-8, 1.6), (8, 1.6)], .7), ([(-5.6, 2), (-5.6, 13)], .6), ([(5.6, 2), (5.6, 13)], .6)), gap=1.08, most=20, seed=10)


# ------------------------------------------------------------------ the high street
def kitchen(L):
    R = place(L, 'Kitchen', Paint='#3a8ac0', Fabric='#ffd070', Adobe='AdobePink'); w = R.w
    R.put('ClayOven', 7.3, 11.6, 270, Glow='#ff9a40*1'); R.put('ClayOven', 7.3, 8.4, 270, Glow='#ff9a40*1', scale=.9); R.put('StewPot', 6.4, 5.4, 0, Glow='#ffb040*1'); R.put('TileCounter', 4.4, 10.2, 270); R.put('TileCounter', 4.4, 7.0, 270); R.wall('SpiceWall', 'e', 5.0 - .4, .5); R.wall('SpiceWall', 'n', 6.6, .6); R.mark('sign', 0, -.31, 0, dy=6.6, text="Juniper's Kitchen", size=.5); R.mark('npc', 5.6, 7.7, 270, key='G')
    # the pit of cushions, the long table, small tables by the arches
    R.put('WagonTable', -4.6, 5.4, 0, scale=.72); [R.put('CushionPile%d' % (k % 2), -4.6 + 1.9 * math.cos(a), 5.4 + 1.9 * math.sin(a), 90 - math.degrees(a) + 180, scale=.72, Paint=('#c84a3a', '#3a8ac0', '#e0a030')[k % 3], Fabric=('#ffd070', '#ff9a70', '#80c8b0')[k % 3]) for k, a in enumerate(np.linspace(.3, .3 + math.tau, 6)[:-1])]
    R.supper(-4.6, 11.9, 1); R.put('PlankTable0', -.9, 12.0, 0, scale=.9); [R.put('PlankBench', -.9, z, a, scale=.9) for z, a in ((11.2, 0), (12.8, 180))]
    [R.round_(x, 2.6, 3, 1.2, 'Room/SideChair', turn=t, Paint=p) for x, t, p in ((1.7, 30, '#3a8ac0'), (5.4, 70, '#c84a3a'))]; [R.wall('Banquette', 'w', z, Adobe='AdobePink', Paint=p) for z, p in ((2.4, '#c84a3a'), (8.2, '#3a8ac0'))]
    # up on the roof beams: beds for the grandchildren, whoever they are
    R.put('CushionPile0', -6.6, 12.2, 130, up=3.7, Paint='#c84a3a'); R.lounge(-3.4, 12.0, 270, up=3.7, rug=0, sides=(0, 1), Paint='#3a8ac0'); R.put('Room/TeaTable', -7.6, 11.0, 0, up=3.7)
    [R.put('Street/Ristra', x, z, 0, up=6.6, scale=1.4, loose=True, name='Sway') for x, z in ((-6, 3), (-2, 3), (2, 6), (6, 3), (0, 9), (3, 12))]; pots(R, ((-8.2, .9), (-2.6, .9), (2.8, .9), (8.2, .9)))
    R.air('Starfall/PourPot', 1.7, 1.9, 2.6, 0, 'Pour', Paint='#3a8ac0'); R.air('Starfall/PourPot', -4.4, 2.3, 11.8, 90, 'Pour', Paint='#c84a3a'); R.air('DanceCactus0', 2.8, 0, 5.2, 180, 'Dance', Pot='#3a8ac0'); R.air('DanceCactus1', -1.4, 0, 1.6, 160, 'Dance', Pot='#e0a030'); [R.air('PlateAir', 3.0 + .7 * math.cos(a), 2.3 + .2 * math.sin(2 * a), 8.4 + 1.4 * math.sin(a), math.degrees(a), 'Float') for a in np.linspace(0, math.tau, 6)[:-1]]; moths(R, 6, (-7, 2), (7, 12), seed=11)
    lamps(R, ((-4.6, 5.4, 6.8), (2.4, 5.6, 6.8), (-3.0, 11.4, 6.8))); [R.lamp(x, 2.8, z) for x, z in ((6.4, 9.8), (-4.6, 5.4), (-6, 12.2), (1.6, 2.8))]
    R.fill(clutter('cosy', ('#3a8ac0', '#ffd070')), (-w + .6, .9), (3.6, 9.2), ok=lambda x, z: math.hypot(x + 4.6, z - 5.4) > 3.0, ways=(([(0, .3), (0, 9), (-1, 10)], 1.0), ([(0, 4), (3.4, 4.4)], .8), ([(0, 9), (2.6, 12), (4.4, 13.2)], .8)), gap=1.08, most=20, seed=11)


def press(L):
    R = place(L, 'Press', Paint='#e0a030', Fabric='#ffe0b0', Glow='#ffd070*1'); w = R.w
    R.put('IronPress', 2.0, 8.8, 180, Glow='#80e0ff*1'); R.put('TypeCase', -.6, 7.6, 100); R.put('TypeCase', 4.8, 7.6, 260); R.put('PaperRolls', 4.6, 10.2, 90); R.put('PaperRolls', 6.8, 12.4, 0, scale=.8); R.mark('sign', 0, -.31, 0, dy=7.0, text='The Archrock Echo', size=.5)
    [R.put('PaperLine', x, z, 0, up=y, loose=True, name='Sway') for x, z, y in ((1.4, 4.2, 5.4), (1.4, 6.4, 5.8), (1.4, 8.6, 5.4), (1.4, 10.6, 5.9))]
    # up in the light: easels, a table of colours, pens that write on the air
    [R.put('Starfall/EaselPic%d' % k, x, z, a, solid=.6) for k, x, z, a in ((0, -5.6, 3.9, 60), (1, -4.4, 6.9, 120), (2, 2.6, 1.6 + .2, 20), (3, 5.4, 2.0, -20))]; R.put('Starfall/Easel', -6.4, 6.0 - .3, 90, solid=.6); R.mark('pens', 4.2, 4.6, 200); R.put('Starfall/InkStand', 4.2, 4.6, 200, Paint='#e0a030'); R.put('Room/Stool', 3.2, 3.0, 0); R.put('Room/Stool', -5.2, 5.4, 0)
    R.wall('WantedWall1', 'e', 6.0, 1.3); R.wall('Starfall/Poster0', 'e', 9.2, 1.9, Glow='#ffd070*1'); R.wall('Starfall/Poster3', 'e', 2.4, 1.9, Glow='#ffd070*1')
    # the editor's loft
    R.put('MarshalDesk', -5.0, 11.4, 180, up=3.5); R.put('Room/SideChair', -5.0, 12.6, 180, up=3.5, Paint='#e0a030'); R.wall('Room/BookShelf0', 'n', -2.2, up=3.5); R.wall('Room/BookShelf1', 'n', .2, up=3.5); R.put('HideSofa0', 3.4, 13.2, 180, up=3.5, scale=.95, Paint='#3a9a92'); R.put('Room/TeaTable', 5.4, 13.0, 0, up=3.5); R.put('RockChair', 6.8, 12.9, 220, up=3.5); R.put('Starfall/Heap4', -7.0, 13.0, 0, up=3.5, Paint='#e0a030')
    R.wall('GoodsShelf0', 'n', -5.6, Glow='#ff9ad0*1'); R.wall('GoodsShelf2', 'n', -3.0); R.wall('OreShelf', 'n', 1.2, .4, Crystal='#ffd070*0.6'); R.put('ClothBolts', -5.4, 11.0, 0, Paint='#e8604c', Fabric='#ffffff')
    R.air('Starfall/QuillAir', -4.4, 5.2, 11.2, 200, 'Write'); R.air('Starfall/BrushAir', -5.9, 1.9, 4.3, 60, 'Paint', Paint='#5a6ad0'); R.air('Starfall/BrushAir', 5.2, 2.0, 2.5, 160, 'Paint', Paint='#c84a3a'); R.air('Starfall/BookFlock', .6, 4.4, 4.6, 60, 'Flock', .6); [R.air('PageAir', -2 + 1.3 * k, 3.4 + .4 * (k % 2), 7.8 - .5 * k, 50 * k, 'Flutter') for k in range(6)]; moths(R, 4, (-6, 2), (6, 11), seed=12)
    lamps(R, ((-1.6, 3.4, 7.0), (4.8, 6.0, 7.0))); [R.lamp(x, 3.0, z) for x, z in ((2, 8.6), (-5.4, 5.4), (4.2, 3.6), (-4.4, 12.0), (3.4, 13.0))]; R.lamp(-3, 6.0, 12, reach=10)
    R.fill(clutter('shop', ('#e0a030', '#5a6ad0')), (-w + .6, .9), (w - .6, 13.4), ok=lambda x, z: not (-2 < x < 6 and 5.6 < z < 11.4), ways=(([(-5.2, .3), (-2.4, 3), (1.8, 5)], .9), ([(-2.4, 3), (-2.6, 9), (-4, 12)], .8), ([(-5.2, 1), (-7, 2), (-7, 4)], .8), ([(0, 3), (6, 4)], .8)), gap=1.08, most=21, seed=12)


def lodge(L):
    R = place(L, 'Lodge', Paint='#c84a3a', Fabric='#e0a030', Glow='#ffd070*1', Rock2='CreamRock'); w = R.w
    R.mark('sign', 0, -.95, 0, dy=5.7, text='The Story Well', size=.6, board=1)
    R.put('StoryFire', 0, 8.6, 0, Glow='#80e0ff*1'); R.mark('fire', 0, 8.6, 0, dy=.2, size=1.3); R.lamp(0, 1.4, 8.6, '#90e0ff', 12, 1.5); R.lamp(0, .6, 7.2, '#ffb060', 8, 1.0)
    for j, (r, h, n) in enumerate(((3.25, -1.08, 7), (4.25, -.72, 9), (5.15, -.36, 9))):          # cushions on the rings, and somewhere to sit between them
        for k in range(n):
            a = 2 * math.pi * (k + .5 * (j % 2)) / n + .4; x, z = r * math.sin(a), 8.6 + r * math.cos(a)
            if math.cos(a) < -.86 or abs(x) > w - 1.2:
                continue
            (k + j) % 2 == 0 and R.put('Starfall/FloorCushion%d' % (k % 2), x, z, math.degrees(a), scale=.9, Paint=('#c84a3a', '#3a9a92', '#e0a030', '#5a6ad0')[(k + j) % 4], Cloth='Blanket', solid=0); R.mark('seat', x, z, math.degrees(a) + 180, h=.24)
    for q, side in ((-1, 'w'), (1, 'e')):
        [R.wall('BookNiche%d' % (k % 3), side, z, off=.55, Glow=g) for k, (z, g) in enumerate(((2.6, '#ffd070*1'), (13.6, '#80e0ff*1'), (16.6, '#ffd070*1')))]; [R.wall('BookNiche%d' % ((k + 1) % 3), side, z, off=.75, up=3.2) for k, z in enumerate((5.6, 8.6, 11.6))]; R.wall('ReadLedge', side, 5.6, off=.5, Paint='#3a9a92', Fabric='#ffd070'); R.wall('ReadLedge', side, 10.8, off=.5, Paint='#c84a3a', Fabric='#ffd070')
    [R.wall('BookNiche%d' % k, 'n', x, off=1.5) for k, x in ((0, -4.4), (1, 4.4))]; R.wall('BookNiche2', 'n', 4.0, off=1.7, up=3.2); R.put('PlankTable3', 2.4, 16.2, 0, scale=.9); [R.put('Room/SideChair', 2.4 + d, 17.0, 180, Paint='#c84a3a') for d in (-.6, .6)]; R.put('Starfall/GlobeBig', -5.0, 15.9, 0, scale=.8, solid=.7); R.put('Room/ScrollBasket', 5.4, 16.0, 0)
    R.put('HideSofa0', 3.0, 18.4, 200, up=3.2, Paint='#3a9a92'); R.put('BarrelSeat', 4.8, 16.2, 220, up=3.2, Fabric='#e0a030'); R.rug(2.8, 16.8, 1, up=3.2); R.put('Starfall/BookTower0', -6.0, 15.6, 0, up=3.2, scale=.42); R.put('BarrelSeat', -5.8, 4.7 - .2, 140, up=3.2, Fabric='#5a6ad0')
    # stories that got up and walked about: spirit beasts round the fire, books in the air
    [R.air('GhostFox%d' % (k % 2), 1.9 * math.sin(a), -1.3, 8.6 + 1.9 * math.cos(a), math.degrees(a) + 90, 'Drift' if k else 'Lope', .8, Glow='#1c94c0*0.6') for k, a in enumerate((.4, 2.6))]; [R.air('GhostFish%d' % k, -2 + 2 * k, 3.4 + .5 * k, 8.0 + k, 60 + 90 * k, 'School', .8, Glow='#1c94c0*0.6') for k in range(3)]; [R.air('Starfall/BookFlock', x, y, z, a, 'Flock', .7) for x, y, z, a in ((0, 5.6, 7.0, 0), (-2, 5.0, 12.0, 120))]; R.air('Starfall/QuillAir', 2.4, 1.9, 16.1, 160, 'Write'); moths(R, 12, (-4, 4), (4, 14), (1.2, 5.6), '#ffd890*1', 13)
    [R.lamp(q * 5.6, y, z, LAMP, 8, 1.1) for q in (-1, 1) for y, z in ((2.2, 3), (2.4, 13.6), (5.4, 6), (5.4, 11.6))]; R.lamp(0, 3.0, 17.6, WARM, 10, 1.2); R.lamp(2, 5.4, 17, WARM, 9); [R.put('PaperLights', x, z, a) for x, z, a in ((-2.0, 3.2, 20), (2.0, 3.2, -20), (-2.8, 15.8, 0))]
    R.fill(clutter('cosy', ('#c84a3a', '#e0a030')), (-w + 1.0, 1.2), (w - 1.0, 18.6), ok=lambda x, z: math.hypot(x, z - 8.6) > 6.2, ways=(([(0, .3), (0, 5)], 1.1), ([(-3, 2), (3, 2)], .8), ([(-5, 15.8), (-4.6, 18.6), (-3, 18.6)], .9)), gap=1.08, most=21, seed=13)


def music(L):
    R = place(L, 'Music', Paint='#c84a3a', Fabric='#ffd070', Glow='#80e0ff*1'); w = R.w
    R.mark('sign', 0, -.95, 0, dy=5.9, text='The Singing Cave', size=.6, board=1)
    R.put('SteamOrgan', 0, 14.8, 180, Glow='#80e0ff*1', Paint='#8a3a5a'); R.put('TubDrums', -4.0, 13.8, 170, Paint='#e0a030'); R.put('GuitarRack', 4.4, 14.6, 200); R.put('SingHorn', 0, 11.4, 180); R.put('SingHorn', -1.7, 11.7, 170); R.put('Sight/Piano', 4.6, 12.4, 210, scale=.95, solid=.9); R.put('Room/Stool', 4.0, 11.6, 0)
    [R.air('BandAir%d' % i, x, y, z, a, 'Float', Glow='#a0f0ff*1') for i, x, y, z, a in ((0, -2.8, 2.5, 12.0, 200), (1, 1.7, 2.7, 11.9, 170), (2, -5.4, 2.4, 11.9, 150), (3, 2.9, 2.2, 12.6, 200))]; R.mark('chimes', -5.7, 9.4 - .2, 140); R.put('Starfall/Chimes', -5.7, 9.2, 140, solid=.7)
    for q in (-1, 1):                           # the ledges either side
        R.lounge(q * 7.0, 6.2, -90 * q, rug=None, sides=(1, 1), Paint=('#c84a3a', '#3a9a92')[q > 0]); R.put('CushionPile0', q * 7.4, 11.2, -100 * q, Paint='#5a6ad0'); R.put('CushionPile1', q * 7.6, 13.6, -120 * q, Paint='#e0a030'); R.put('LampCrook', q * 6.3, 2.9, 90 + 90 * q, scale=.85)
        R.put('BarrelSeat', q * 4.6, 2.2, q * -30, Fabric='#c84a3a')
    [R.air('DanceCactus%d' % (k % 2), 3.2 * math.cos(a), -.3, 6.6 + 3.2 * math.sin(a), 270 - math.degrees(a), 'Dance', Pot=('#c84a3a', '#3a9a92', '#e0a030')[k % 3]) for k, a in enumerate((.6, 2.5, 3.8, 5.6))]; [R.air('NoteAir%d' % (k % 2), -5 + 1.5 * k, 3.4 + .7 * (k % 3), 8.6 + (k * 5) % 5, 40 * k, 'Float', 1.3, Glow=('#80e0ff*1', '#ffd070*1', '#ff9ae0*1')[k % 3]) for k in range(9)]; moths(R, 10, (-6, 3), (6, 14), (2.4, 6), '#a0f0ff*1', 14)
    R.lamp(0, 3.4, 12.6, '#a0e8ff', 11, 1.4); R.lamp(0, 3.4, 6.6, WARM, 11, 1.2); [R.lamp(q * 7.2, 3.0, z, LAMP, 8, 1.1) for q in (-1, 1) for z in (5.6, 12)]; lamps(R, ((0, 6.6, 6.7),), 0); [R.put('PepperLights', x, 10.4, 0, up=5.2, loose=True, name='Sway', scale=1.3, Glow='#ff9a50*1') for x in (-4.1, 0, 4.1)]
    R.fill(clutter('cosy', ('#c84a3a', '#3a9a92')), (-w + 1.1, 1.0), (w - 1.1, 14), ok=lambda x, z: math.hypot(x, z - 6.6) > 4.8 and not (abs(x) < 6.6 and z > 10), ways=(([(0, .3), (0, 4)], 1.8), ([(-5.6, 8), (-5.6, 11)], .9), ([(5.6, 8), (5.6, 11)], .9)), gap=1.08, most=20, seed=14)


def bath(L):
    R = place(L, 'Bath', Paint='#3a9ac0', Fabric='#ffffff', Glow='#80e8ff*1'); w = R.w
    for k, (P, bed, wet) in POOLS.items():      # the water's the game's; so is what rises off it
        c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); r = min(math.hypot(p[0] - c[0], p[1] - c[1]) for p in P); q = max(math.hypot(p[0] - c[0], p[1] - c[1]) for p in P) * 1.01; R.put('PoolDisc', c[0], c[1], 0, up=wet, scale=(q, 1, q), solid=0, Water='Spring'); R.mark('steam', c[0], c[1], 0, up=wet, r=round(r, 2)); R.lamp(c[0], wet + .9, c[1], '#80e8ff', 5 + r, 1.3)
        n = {'warm': 14, 'left': 7, 'right': 7, 'top': 6}[k]
        for j in range(n):
            a = 2 * math.pi * (j + .3) / n; p = P[int(j * len(P) / n)]; x, z = c[0] + (p[0] - c[0]) * .86, c[1] + (p[1] - c[1]) * .86; R.mark('seat', x, z, math.degrees(math.atan2(c[0] - x, c[1] - z)), up=bed + .42, h=.10)
    [R.put('WaterSpill', x, z, a, up=y, Glow='#a0f0ff*1') for x, z, a, y in ((0, 15.1, 180, .80), (-4.6, 11.3, 160, .36), (4.6, 11.3, 200, .36))]
    [R.put('StoneBed', x, z, a, Fabric=c) for x, z, a, c in ((-11.0, 2.4, 60, '#ffffff'), (-11.2, 5.0, 75, '#80d0e0'), (11.0, 2.4, -60, '#ffd8a0'), (11.2, 5.0, -75, '#ffffff'))]; R.wall('TowelShelf', 'w', 7.8, off=.9, Paint='#c84a3a'); R.wall('TowelShelf', 'e', 7.8, off=.9, Paint='#3a9ac0', Fabric='#ffd070'); [R.put('CopperTub', x, z, a) for x, z, a in ((-11.0, 11.0, 90), (11.0, 11.0, 270))]
    [R.put('Banquette', q * 9.6, 1.0, 0, Adobe='AdobeWhite', Paint='#3a9ac0', scale=.9) for q in (-1, 1)]; pots(R, ((-6.4, 1.2), (6.4, 1.2), (-6.0, 12.4), (6.0, 12.4), (-12, 13.4), (12, 13.4)))
    [R.put('GhostReed%d' % (k % 2), x, z, k * 60, up=y, Glow='#80f0d0*1') for k, (x, z, y) in enumerate(((-6.9, 8.6, 0), (6.9, 8.6, 0), (3.0, 7.6, -.14), (-3.4, 5.0, -.14), (-10.6, 17.0, .45), (10.6, 17.0, .45), (2.6, 18.4, .9), (-2.6, 18.4, .9)))]; [R.put('Green/Crystals%d' % (k % 2), x, z, k * 50, scale=1.5, Crystal='#80e8ff*0.8', Rock='#c8a090') for k, (x, z) in enumerate(((-12.0, 16.4), (12.0, 16.4), (-5.4, 18.4), (5.4, 18.4)))]
    [R.air('BubbleAir', -8 + 1.6 * k, 1.4 + .6 * (k % 4), 4 + (k * 5) % 13, 0, 'Drift', .8 + .3 * (k % 3), Glow='#c0f4ff*1') for k in range(12)]; [R.air('GhostFish%d' % (k % 3), 2.4 * math.cos(a), -.42, 6.4 + 1.8 * math.sin(a), math.degrees(-a), 'School', .7, Glow='#1c94c0*0.6') for k, a in enumerate((.3, 2.2, 4.4))]; R.air('Starfall/PourPot', -8.8, 2.2, 13.4, 0, 'Pour', Paint='#3a9ac0'); [R.air('TowelAir', x, 1.9, z, a, 'Float', Fabric=c) for x, z, a, c in ((-9.6, 8.6, 40, '#ffffff'), (9.4, 9.0, -30, '#ffd8a0'), (3.6, 12.4, 0, '#80d0e0'))]
    [R.lamp(x, 3.2, z, c, 9, 1.1) for x, z, c in ((-11, 4, WARM), (11, 4, WARM), (-10, 12, '#a0e8ff'), (10, 12, '#a0e8ff'), (0, 1.6, WARM))]; [R.put('PaperLights', x, z, a) for x, z, a in ((-4.4, 1.2, 0), (4.4, 1.2, 0), (-7.0, 11.8, 0), (7.0, 11.8, 0))]; R.mark('sign', 0, -.32, 0, dy=7.3, text='The Hot Spring', size=.6)


def depot(L):
    R = place(L, 'Depot', Paint='#3a7a5a', Fabric='#ffd070', Glow='#ffd070*1'); w = R.w
    R.put('TicketCage', 7.2, 7.4, 180, Paint='#3a7a5a'); R.mark('npc', 7.2, 8.5, 180, key='H'); R.mark('tickets', 7.2, 7.0, 180); R.wall('GoodsShelf2', 'n', 6.0); R.wall('Sight/KeyRack', 'n', 8.9, 1.0, scale=.36); R.put('MarshalDesk', 7.4, 11.6, 180, scale=.85); R.put('Room/SideChair', 7.4, 12.8, 180, Paint='#3a7a5a')
    [R.put('StationBench', x, z, a) for x, z, a in ((-4.2, 7.4, 0), (-.9 + .3, 7.4, 0))]; R.put('Sight/Stove', -2.4, 9.6, 180, scale=.95, solid=.8); R.mark('hearth', -2.4, 10.0, 180); R.put('StationBench', 3.6, 3.0, 90); R.put('Luggage0', -8.6, 2.2, 40); R.put('Luggage1', -6.6, 1.4, -20); R.put('Luggage0', 2.6, 1.2, 100, Paint='#5a6ad0'); R.put('Sight/LuggageCart', 9.4, 2.4, 80, solid=.8)
    R.put('ToyTown', -6.6, 12.4, 0, Glow='#ffd070*1', Paint='#c84a3a'); R.mark('toytrain', -6.6, 12.4, 0); R.wall('Starfall/Poster1', 'w', 12.0, 1.7, Glow='#ffd070*1'); R.wall('Starfall/Poster0', 'w', 2.6, 1.7, Glow='#ffd070*1'); R.wall('BookNiche1', 'n', .6, Rock2='Boards', scale=.95); R.mark('sign', 0, -.31, 0, dy=7.4, text='Archrock', size=.7)
    # the telegraph
    R.put('Telegraph', -6.4, 12.6, 180, up=3.5); R.put('Room/SideChair', -6.4, 11.7, 0, up=3.5, Paint='#3a7a5a'); R.lounge(1.0, 12.4, 270, up=3.5, rug=0, sides=(0, 0), Paint='#c84a3a'); R.wall('Room/BookShelf0', 'n', -3.2, up=3.5); R.put('BarrelSeat', -3.4, 11.6, 200, up=3.5, Fabric='#3a7a5a'); R.put('Starfall/GlobeBig', -8.6, 12.8, 0, up=3.5, scale=.75, solid=.7); R.wall('OreShelf', 'w', 12.3, .4, up=3.5)
    R.air('Starfall/PourPot', -2.4, 2.4, 8.2, 0, 'Pour', Paint='#3a7a5a'); R.air('TicketAir', 7.2, 2.3, 5.8, 0, 'Flutter'); [R.air('PageAir', -4 + 1.6 * k, 4.6 + .3 * (k % 2), 9.0 - .6 * k, 50 * k, 'Flutter') for k in range(4)]; R.air('AirHat1', -4.6, 2.2, 5.4, 0, 'Drift'); R.air('Starfall/BroomSweep', .8, 0, 3.0, 0, 'Sweep'); moths(R, 5, (-8, 2), (8, 11), seed=16)
    lamps(R, ((-2.4, 4.0, 7.0), (6.8, 5.0, 7.0))); [R.lamp(x, 3.0, z) for x, z in ((-2.4, 7.4), (7.2, 10.4), (-6.6, 12.2), (7.4, 4.4), (-7.6, 3.4))]; R.lamp(-3, 6.0, 12, reach=10)
    R.fill(clutter('shop', ('#3a7a5a', '#c84a3a')), (-w + .6, .9), (w - .6, 13.2), ok=lambda x, z: not (4.4 < x and z > 5.6), ways=(([(0, .3), (0, 4.4), (7.2, 5.4)], 1.0), ([(-9.6, .5), (-8, 4), (0, 4.4)], .9), ([(-10.2, 3), (-10.2, 5)], .8), ([(0, 4.4), (-2.4, 5.6)], 1.0), ([(-8, 4), (-7.6, 10.6)], .8)), gap=1.08, most=23, seed=16)


def garden(L):
    R = place(L, 'Garden', Paint='#3a9a70', Fabric='#ffd070', Glow='#80ffd0*1', Leaf='#6aa858'); w = R.w
    [R.put('GreatCactus%d' % i, x, z, a, scale=s, Petal=p, Leaf=l) for i, x, z, a, s, p, l in ((4, -7.4, 7.6, 0, 1.25, '#ff7a9a', '#5a9878'), (3, -5.4, 12.6, 70, 1.15, '#ffd060', '#7aa858'), (0, -7.4, 11.2, 80, 1.15, '#ff9a50', '#8ab84a'), (1, 7.0, 4.8, 0, 1.1, '#e0a0ff', '#5a9860'), (2, 6.4, 7.8, 0, 1.1, '#ff7a9a', '#7aa858'), (2, -6.0, 5.0, 0, .9, '#ffd060', '#5a9878'))]
    [R.put('Scrub%d' % (k % 5), x, z, k * 60, scale=s, Leaf=LEAF[k % 3], Petal=BLOOM[k % 5]) for k, (x, z, s) in enumerate(((-7.6, 4.8, .8), (-5.6, 7.0, .9), (-4.6, 10.0, .8), (-7.4, 13.0, .8), (7.8, 6.8, .8), (6.0, 5.8, .7), (-6.4, 9.4, .8)))]
    R.mark('sign', 0, -.45, 0, dy=6.5, text='The Glass Garden', size=.5, board=1)
    R.put('PoolDisc', .4, 6.8, 0, up=-.16, scale=(2.2, 1, 2.2), solid=0, Water='Spring'); [R.put('GhostReed%d' % (k % 2), .4 + 1.5 * math.cos(a), 6.8 + 1.5 * math.sin(a), k * 70, up=-.14 if k % 2 else -.5, Glow=('#80ffd0*1', '#ff9ae0*1')[k // 2 % 2]) for k, a in enumerate((.2, 1.5, 2.6, 3.8, 5.0))]; [R.air('GhostFish0', .4 + .9 * math.cos(a), -.34, 6.8 + .9 * math.sin(a), math.degrees(-a), 'School', .6, Glow='#1c94c0*0.6') for a in (0, 2.1, 4.2)]; R.lamp(.4, .9, 6.8, '#80ffd8', 7, 1.2)
    R.round_(5.6, 12.4, 3, 1.25, 'BarrelSeat', Fabric='#3a9a70'); R.put('GlassCase', .4, 12.9, 180); R.put('Starfall/PotBench', 2.8 - .2, 1.3, 0, solid=.9); R.put('PlankBench', -2.0, 3.6 + .4, 60); R.put('PlankBench', 3.4, 3.4, -60)
    # the loft among the leaves
    R.put('CushionPile0', 7.0, 12.6, 240, up=3.4, Paint='#3a9a70'); R.put('RockChair', 4.8, 13.0, 200, up=3.4); [R.put('Planter%d' % k, x, z, a, up=3.4, scale=.9) for k, x, z, a in ((1, 6.4, 10.0, 0), (2, 8.0, 11.6, 90))]
    [R.put('HangLamps0', x, z, 0, up=6.9, loose=True, name='Sway', Glow='#a0ffd0*1') for x, z in ((-3.6, 5.2), (3.4, 8.6))]; [R.put('Green/HangingBasket', x, z, 40 * k, up=6.6, scale=1.4, Leaf=LEAF[k % 3], Petal=BLOOM[k % 5]) for k, (x, z) in enumerate(((-1.6, 2.4), (4.6, 2.4), (-2.6, 9.6), (1.8, 10.4)))]
    [R.air('DanceCactus%d' % (k % 2), x, y, z, a, 'Dance', Pot=('#c84a3a', '#3a9a92')[k % 2]) for k, (x, y, z, a) in enumerate(((-3.4, 0, 8.2, 60), (4.2, 0, 9.4, 200), (-1.0, .45, 12.4, 170)))]; R.air('Starfall/PourPot', -4.8, 2.0, 7.6, 270, 'Pour', Paint='#3a9a70'); [R.air('BloomAir', -4 + 1.3 * k, 2.2 + .5 * (k % 3), 4 + (k * 3) % 8, 50 * k, 'Flutter', Petal=BLOOM[k % 5]) for k in range(9)]; moths(R, 8, (-6, 3), (7, 13), (1.4, 5), '#c0ffb0*1', 17)
    [R.lamp(x, 3.0, z, c, 9, 1.0) for x, z, c in ((-6, 8, '#d0ffc0'), (6, 5, '#d0ffc0'), (5.6, 12, WARM), (0, 2, WARM))]; R.lamp(6.4, 5.8, 11.8, WARM, 8)
    R.fill(clutter('green', ('#d07848', '#ff7a9a')), (-w + .5, 1.0), (w - .5, 13.4), ok=lambda x, z: math.hypot(x - .4, z - 6.8) > 2.6, ways=(([(0, .3), (0, 3.4), (-2.6, 6), (-2.6, 9), (2.8, 10), (2.8, 11.6)], 1.0), ([(0, 3.4), (3.4, 6), (2.8, 10)], .9), ([(2.8, 12), (-2.0, 13.2)], .8)), gap=1.08, most=24, seed=17)


# ------------------------------------------------------------------ where you arrive
def welcome(L):
    R = place(L, 'Welcome', Paint='#c84a3a', Fabric='#ffd070'); w = R.w
    R.wall('Room/Hearth', 'w', 6.0, solid=.95); R.mark('hearth', -w + .8, 6.0, 90); R.put('HideSofa0', -2.6, 6.0, 270, Paint='#c84a3a'); R.put('HideSofa1', -4.4, 4.7, 20, Paint='#3a9a92'); R.put('HideSofa1', -4.4, 7.3, 160, Paint='#e0a030'); R.put('WagonTable', -4.3, 6.0, 0, scale=.66)
    # the boards: who's here, what this is, how to behave, what time it is
    for what, x, z, a, d, k in (('guide', -1.4, 11.86, 180, 2.35, 1.09), ('rules', 2.95, 11.86, 180, 2.15, .97), ('players', -5.75, 11.86, 180, 2.15, .97), ('credits', w - .14, 4.6, 270, 2.15, .97), ('clock', -w + .14, 9.5, 90, 2.15, .97)):
        R.put('Starfall/BoardBig', x, z, a, up=.24 + d, scale=k, solid=.6); R.mark('board', x, z, a, up=.24 + d, what=what)
    R.mark('settings', 1.6, .42, 0, dy=1.55)
    R.put('Counter2', 5.4, 9.6, 180, Paint='#c84a3a'); R.wall('GoodsShelf3', 'n', 6.4 + .4, up=.24, scale=.95); R.put('StationBench', 2.0, 5.4, 90); R.put('Luggage0', 6.6, 2.0, 200); R.put('Luggage1', 5.0, 1.4, 30); R.put('Starfall/HatStand', -7.6, 1.2, 0); pots(R, ((-6.6, 1.0), (-2.6, 1.0), (7.6, 1.0)))
    R.lounge(5.6, 3.4, 0, up=3.5, rug=0, sides=(1, 1), Paint='#3a9a92'); R.put('Starfall/BookTower0', 4.2, 6.2, 0, up=3.5, scale=.4); R.wall('HatWall0', 'e', 5.4, .8, up=3.5)
    R.air('Starfall/PourPot', -4.3, 1.9, 6.0, 0, 'Pour', Paint='#c84a3a'); R.air('AirHat0', 0, 2.8, 4.4, 0, 'Drift'); R.air('Roller', .6, .45, 2.4, 90, 'Drift', .8); R.air('Starfall/QuillAir', 5.0, 1.8, 9.6, 200, 'Write'); moths(R, 6, (-6, 2), (6, 10), seed=18)
    lamps(R, ((0, 4.0, 7.0), (0, 9.4, 7.0))); [R.lamp(x, 3.2, z) for x, z in ((-4, 6), (-1.6, 9.6), (5.4, 8.4), (3, 2.4), (5.6, 1.6 + 4))]; R.mark('sign', 0, -.33, 0, dy=6.9, text='Visitors’ Rest', size=.62)
    R.fill(clutter('cosy', ('#c84a3a', '#3a9a92')), (-w + .6, .9), (w - .6, 9), ways=(([(0, .3), (0, 9)], 1.1), ([(-1, 9.6), (7, 10.4)], .8), ([(7.3, 11), (7.3, 9)], .8), ([(0, 3), (3, 3.4)], .8), ([(-6, 9.6), (3, 9.6)], .9)), gap=1.08, most=19, seed=18)


def glass(L):
    R = place(L, 'Glass', Paint='#5a6ad0', Fabric='#ffd8a0', Glow='#ffe0a0*1'); w = R.w
    R.put('Starfall/MirrorBig0', 0, 11.86, 180, up=2.6, scale=1.25, solid=.5); R.mark('mirror', 0, 11.80, 0, up=2.6, w=7.0, h=4.0, group='Glass')
    for q in (-1, 1):
        s = 'w' if q < 0 else 'e'; R.mark('mirror', q * (w - .06), 3.2, 90 * q, up=.24 + 1.9, w=2.2, h=3.2, group='Glass'); R.mark('mirror', q * (w - .06), 6.8, 90 * q, up=.24 + 1.9, w=2.2, h=3.2, group='Glass'); [R.put('Starfall/MirrorBig1', q * (w - .10), z, -90 * q, up=.24 + 1.9, scale=.95, solid=.5) for z in (3.2, 6.8)]
        R.put('BarrelSeat', q * 6.6, 2.0, q * -20, Fabric='#5a6ad0'); R.put('CushionPile1', q * 6.4, 8.0, q * -120, Paint='#e07aa8', scale=.8); R.put('WigTable%d' % (q > 0), q * 6.0, 10.0, 0, Glow='#ffd070*1'); R.put('LampCrook', q * 4.6, 10.8, 90 - 90 * q, scale=.9); R.put('DressForm%d' % (0 if q < 0 else 2), q * 4.4, 1.6, 180)
    [R.put('PaperLights', 3.0 * math.cos(a), 5.4 + 3.0 * math.sin(a), 0, up=-.24, scale=.7) for a in (.9, 2.24, 4.04, 5.38)]
    [R.air('AirHat%d' % k, 2.0 * math.cos(a), 2.6 + .2 * k, 5.4 + 2.0 * math.sin(a), 60 * k, 'Drift', Paint='#5a6ad0') for k, a in enumerate((.2, 2.3, 4.4))]; R.air('Starfall/BrushAir', 5.6, 1.9, 9.2, 90, 'Paint', Paint='#ffd070'); [R.air('GemAir%d' % (k % 3), -4 + 1.6 * k, 4.0 + .4 * (k % 2), 4 + (k * 3) % 6, 50 * k, 'Float') for k in range(6)]; moths(R, 8, (-6, 2), (6, 10), (2.6, 6), '#c8d8ff*1', 19)
    lamps(R, ((0, 5.4, 7.0),), 1); [R.lamp(x, 3.2, z, '#ffe8d0', 10, 1.2) for x, z in ((0, 9.6), (-5.6, 4.6), (5.6, 4.6), (0, 2.6))]; R.mark('sign', 0, -.33, 0, dy=6.3, text='Hall of Mirages', size=.56); R.mark('lampswitch', 2.4, .40, 0, dy=1.4, group='RoomGlass')
    R.fill(clutter('cosy', ('#5a6ad0', '#ffd8a0')), (-w + .8, .9), (w - .8, 9.2), ok=lambda x, z: math.hypot(x, z - 5.4) > 3.8, ways=(([(0, .3), (0, 9.6)], 1.6), ([(-4.2, 2), (-4.2, 9)], .8), ([(4.2, 2), (4.2, 9)], .8)), gap=1.08, most=18, seed=19)


# ------------------------------------------------------------------ the Dusty Lantern
def saloon(L):
    f = lambda x, z: FLOORS['Steam0'].y(x, z); R = Place(L, 'Saloon', STEAMER, f, HX - .22, HMID, Paint='#c84a3a', Fabric='#ffd070', Glow='#ffd070*1')
    # the bar, along the west side under the gallery
    [R.put('Sight/BarBack', -HX + .28, z, 90, up=.04, solid=.95, Glow='#ffd070*1') for z in (-8.6, -5.5, -2.4)]; [R.put('Sight/BarFront', -4.05, z, 90, up=.04, solid=.95) for z in (-9.0, -6.8, -4.6, -2.4)]; R.mark('npc', -5.3, -5.6, 90, up=.04, key='Q'); [R.put('SaddleStool', -2.75, z, 270, up=.04, Paint=p) for z, p in ((-9.0, '#c84a3a'), (-7.7, '#3a9a92'), (-6.4, '#e0a030'), (-5.1, '#5a6ad0'), (-3.8, '#c84a3a'), (-2.5, '#3a9a92'))]
    [R.mark('mug', -3.9, z, 0, up=1.33) for z in (-8.4, -7.1, -5.8, -4.4, -3.1)]; R.mark('bell', -4.0, -9.7, 90, up=1.33)
    # tables; the piano; the stage with its screen, nothing in front of it
    [R.round_(x, z, n, 1.3, 'Room/SideChair' if k % 2 else 'BarrelSeat', up=.04, turn=t, Paint=p, Fabric=p) for k, (x, z, n, t, p) in enumerate(((.6, -15.6, 4, 20, '#c84a3a'), (-1.6, -12.8, 4, 60, '#3a9a92'), (2.2, -12.2, 4, 10, '#e0a030')))]; R.put('Sight/CardTable', 4.6, -7.6, 0, up=.04, scale=.58, solid=.7); [R.put('Room/SideChair', 4.6 + 1.45 * math.sin(a), -7.6 + 1.45 * math.cos(a), math.degrees(a) + 180, up=.04, Paint='#c84a3a') for a in (.5, 1.75, 3.0, 4.25, 5.5)]
    [R.put('PlankBench', x, z, 0, up=.04) for x, z in ((-1.25, -7.4), (1.25, -7.4), (-1.25, -5.6), (1.25, -5.6), (-1.25, -3.8), (1.25, -3.8))]; R.put('Sight/Piano', 5.4, -3.6, 270, up=.04, scale=.95, solid=.9); R.mark('pianokeys', 5.4, -3.6, 270, up=.04, scale=.95); R.put('Room/Stool', 4.2, -3.6, 0, up=.04); R.put('HornBox', 5.8, -.9, 270, up=.04, Paint='#3a9a92')
    R.put('Starfall/ScreenFrame', 0, HMID - .22, 180, up=2.78, scale=(.78, .74, .8), Gold='#ffd070'); R.mark('video', 0, HMID - .32, 180, up=2.78, name='Saloon', w=5.6, h=3.15); R.mark('videopanel', 5.0, .30, 180, up=1.55); [R.put('Sight/StageCurtain', q * 5.2, HMID - .5, 180, up=5.0, scale=(1.3, .86, 1), Cloth='Velvet') for q in (-1, 1)]
    R.put('GuitarRack', -5.4, 3.6, 130, up=.62); R.put('SingHorn', -3.9, 1.7, 180, up=.62) ; R.air('BandAir0', -4.6, 2.9, 2.6, 160, 'Float', Glow='#80e0ff*1'); R.air('BandAir1', 4.5, 3.0, 2.8, 200, 'Float', Glow='#80e0ff*1'); R.air('BandAir3', 5.3, 2.6, 3.8, 230, 'Knit', Glow='#ffd070*1')
    # the front corners, by the stairs
    for q in (-1, 1):
        R.put('Banquette', q * 3.4, -21.55, 0, up=.04, scale=.8, Adobe='WhiteWood', Paint='#c84a3a'); R.put('Green/PotAgave', q * 2.0, -21.3, 0, up=.04, scale=1.2, Leaf='#7aa858', Pot='#c84a3a')
    # the gallery: small tables looking down, somewhere quiet at each end
    U = UP1 + .02
    for q in (-1, 1):
        [R.put('Room/RoundTable', q * 5.3, z, 0, up=U, scale=.75, solid=.7) or [R.put('Room/SideChair', q * 5.3, z + e * 1.0, 90 - 90 * e, up=U, Paint=('#c84a3a', '#3a9a92')[(k + (e > 0)) % 2]) for e in (-1, 1)] for k, z in enumerate((-8.0, -3.4, .4))]; R.put('Green/PotFlowers0', q * 6.0, -10.4, 0, up=U, Petal='#ffd060', Pot='#3a9a92')
    R.lounge(-3.6, 3.9, 90, up=U, rug=0, sides=(0, 0), Paint='#5a6ad0'); R.lounge(3.6, 3.9, 270, up=U, rug=0, sides=(0, 0), Paint='#c84a3a'); [R.put('BarrelSeat', x, -20.9, 180, up=U, Fabric=c) for x, c in ((-4.6, '#c84a3a'), (4.6, '#e0a030'))]
    [R.wall('Starfall/Poster%d' % k, 'w' if x < 0 else 'e', z, 0, up=U + 1.9, off=.05, Glow='#ffd070*1') for k, x, z in ((0, -1, -1.0 - 6), (1, 1, -7.0))]
    # light: wagon wheels of candles, lamps under the gallery
    [R.put('Sight/WheelChandelier', 0, z, 0, up=UP2 - 2.6, scale=1.5, loose=True, name='Sway', Glow='#ffd070*1') for z in (-16.8, -6.0)]; [R.lamp(0, UP1 + 1.4, z, WARM, 13, 1.5) for z in (-16.8, -9, -2)]; [R.lamp(q * 5.0, 3.4, z, LAMP, 7, 1.1) for q in (-1, 1) for z in (-9, -5, -1)]; [R.lamp(q * 5.4, UP1 + 2.8, z, LAMP, 7, 1.0) for q in (-1, 1) for z in (-8, 3)]; R.lamp(0, 3.4, 2.6, '#ffd8a0', 8, 1.0); [R.lamp(q * 3.6, 2.8, -20.4, LAMP, 7, 1.0) for q in (-1, 1)]; R.mark('lampswitch', 1.95, HZ0 + .34, 0, up=1.45, group='Saloon')
    # what it gets up to: cards dealing themselves, hats dancing, glasses polishing
    R.air('CardFlock', 4.6, 2.6, -7.6, 0, 'Flock', .8); R.air('CardFlock', 0, UP1 + 2.2, -12, 90, 'Flock'); [R.air('AirHat%d' % k, -1.6 + 1.6 * k, 3.4 + .3 * k, -13.6 + 2.2 * k, 50 * k, 'Drift') for k in range(3)]; [R.air('MugAir', -5.0, 1.9 + .2 * (k % 2), -8.0 + 1.6 * k, 40 * k, 'Float') for k in range(4)]; R.air('Starfall/PourPot', -3.7, 2.1, -7.4, 90, 'Pour', Paint='#c84a3a'); R.air('GhostFish2', 0, UP1 + 3.2, -7, 0, 'School', 1.0, Glow='#1c94c0*0.6'); R.air('GhostFish1', 2, UP1 + 2.6, -14, 180, 'School', 1.0, Glow='#1c94c0*0.6'); moths(R, 12, (-4, -19), (4, 1), (2.4, UP1 + 3.4), seed=20)
    R.fill(clutter('cosy', ('#c84a3a', '#3a9a92')), (-6.2, -21.2), (6.2, -.8), y=lambda x, z: .04, ok=lambda x, z: True, ways=(([(0, -22), (0, -17.4)], 1.5), ([(-5.35, -20.6), (-5.35, -10.4)], 1.2), ([(5.35, -20.6), (5.35, -10.4)], 1.2), ([(0, -18), (-3.6, -11.4), (-2.0, -9), (-2.2, .0)], .7), ([(0, -18), (3.4, -10), (2.9, 0)], .7), ([(-5.4, -10.6), (-5.4, 1)], .8), ([(5.5, .4), (4.6, 5.4)], .7), ([(-6.4, -5), (-5.4, -5)], .6)), gap=1.08, most=21, seed=20)


def cardroom(L):
    f = lambda x, z: FLOORS['Steam0'].y(x, z); R = Place(L, 'RoomCards', STEAMER, f, HX - .22, HZ1 - .22, Paint='#5a6ad0', Fabric='#3a9a72', Glow='#ffd060*1')
    R.put('Sight/Roulette', 0, 9.0, 0, solid=.8); R.put('Billiards', 0, 13.6 - .2, 0, scale=.9, Fabric='#8a3a5a'); [R.put('Sight/CardTable', q * 4.7, 14.6, 0, scale=.6, solid=.7) for q in (-1, 1)]; [R.put('BarrelSeat', q * 4.7 + 1.55 * math.sin(a), 14.6 + 1.55 * math.cos(a), math.degrees(a) + 180, Fabric=('#c84a3a', '#5a6ad0', '#e0a030')[j % 3], scale=.92) for q in (-1, 1) for j, a in enumerate((.6, 2.2, 3.8, 5.4)) if abs(q * 4.7 + 1.55 * math.sin(a)) < 6.0]
    [R.put('Sight/SlotMachine', q * (HX - .85), z, -90 * q, solid=.9, Glow='#ffd060*1') for q in (-1, 1) for z in (7.4, 9.1)]; [R.put('Sight/SlotMachine', x, HZ1 - .85, 180, solid=.9, Glow='#ff9ad0*1') for x in (-1.0, .8)]; R.put('HornBox', -2.8, HZ1 - .8, 180, Paint='#c84a3a'); R.put('Fortune', 3.0, HZ1 - .9, 180, Fabric='#5a6ad0', Glow='#80ffd0*1'); R.mark('fortune', 3.0, HZ1 - 1.1, 180); R.mark('dice', -4.7, 18.0, 0); R.put('Starfall/ChessTable', -4.7, 18.0, 0, solid=.7)
    R.air('CardFlock', -4.7, 2.6, 14.6, 0, 'Flock', .8); R.air('CardFlock', 4.7, 2.5, 14.6, 90, 'Flock', .8); [R.air('DiceAir', -.6 + .6 * k, 2.3 + .2 * (k % 2), 9.0, 40 * k, 'Float', Paint=('#c84a3a', '#ffffff', '#5a6ad0')[k]) for k in range(3)]; moths(R, 5, (-5, 7), (5, 18), (2, 4), '#80ffd0*1', 21)
    [R.lamp(x, 3.6, z, c, 9, 1.2) for x, z, c in ((0, 9, WARM), (-4.4, 14.4, WARM), (4.4, 14.4, WARM), (0, 17, '#80e0ff'))]; [R.put('HangLamps1', x, z, 0, up=UP1 - .3, loose=True, name='Sway', scale=.8) for x, z in ((0, 13.4), (-4.7, 14.6), (4.7, 14.6))]
    R.fill(clutter('cosy', ('#5a6ad0', '#c84a3a')), (-5.9, 6.8), (5.9, 19.2), ways=(([(-5.2, 6.2), (-3.0, 8), (-2.4, 17)], .8), ([(5.2, 6.2), (3.0, 8), (2.4, 17)], .8), ([(-6.4, 12), (6.4, 12)], .9)), gap=1.08, most=18, seed=21)


def cabins(L):
    """Four cabins that shut, each somebody's idea of a rest."""
    C = (('Hayride', -3.35, 9.6, '#c84a3a', '#e0a030'), ('Moonrise', 3.35, 9.6, '#5a6ad0', '#c8b0ff'), ('Driftwood', -3.35, 16.5, '#3a9a92', '#ffd8a0'), ('Ember', 3.35, 16.5, '#a83a2a', '#ffb070')); U = UP1 + .02
    for k, (n, x, z, p, c) in enumerate(C):
        q = 1 if x > 0 else -1; far = z > 13; R = Place(L, 'RoomCabin' + n, STEAMER, None, 3.1, 3.3, Paint=p, Fabric=c, Glow='#ffd070*1'); dz = 9.0 if not far else 17.2; zz = 6.4 if not far else 13.4; R.group = 'RoomCabin' + n
        R.put('Starfall/GrandBed%d' % (k % 2), q * 1.35, z + (1.5 if far else 1.6) * (1 if far else 1) - (0 if far else 0), 90 * q, up=U, solid=.95, scale=.92, Cloth='Blanket', Paint=p, Fabric=c); R.mark('seat', q * 2.3, z + 1.55, 90 * q, up=U, h=.6); R.put('HideSofa1', q * 1.0, z - 2.1, 30 * q, up=U, Paint=c); R.put('Room/TeaTable', q * 2.1, z - 2.4, 0, up=U); R.put('BarrelSeat', q * 3.4, z - 2.3, -40 * q, up=U); R.rug(q * 2.9, z - .6, 1, 0, 1.15, up=U)
        R.put('Room/Trunk', q * 5.6, z + 2.6, 180, up=U, solid=.9); R.put('Room/BookShelf%d' % (k % 2), q * .36, z - .3, 90 * q, up=U, scale=.8, solid=.9); R.put('Starfall/LampTall', q * 5.9, z - 2.6, 0, up=U, Glow='#ffd070*1', Paint=p); R.put('Green/PotAgave', q * 5.9, z + 1.2, 0, up=U, Leaf='#7aa858', Pot=p)
        R.lamp(q * 3.2, U + 2.9, z, WARM, 8, 1.2); R.lamp(q * 5.2, U + 1.7, z - 2.4, LAMP, 5, .9); R.put('HangLamps0', q * 3.2, z - .4, 0, up=UP2 - .3, loose=True, name='Sway', scale=.8); moths(R, 3, (q * 3.2 - 1.6, z - 2), (q * 3.2 + 1.6, z + 2), (U + 1.6, U + 3), seed=30 + k); R.air('AirHat%d' % (k % 3), q * 4.4, U + 2.2, z + .6, 40 * k, 'Drift')
        # the way in's on the promenade; a mark in the middle of the doorway, looking out
        L.group = 'RoomCabin' + n
        with R.here():
            L.mark('lock', (q * HX, U, dz), 90 * q, group=n, w=1.3, h=2.45, x=round(q * 3.35, 2), z=z, hx=3.2, hz=3.3, hy=2.2, y=round(U + 2.0, 2)); L.mark('lampswitch', (q * (HX - .30), U + 1.4, dz + 1.15), 270 if q > 0 else 90, group='RoomCabin' + n); L.mark('sign', (q * (HX + .06), U + 2.86, dz), 90 * q + 180, text=n, size=.26)


def texas(L):
    R = Place(L, 'RoomTexas', STEAMER, None, 3.1, 15.6, Paint='#3a5a8a', Fabric='#ffd070', Glow='#ffd070*1')
    R.put('PlankTable3', 0, 9.6, 90, up=UP2); [R.put('Room/SideChair', q * 1.15, z, -90 * q, up=UP2, Paint='#c84a3a') for q in (-1, 1) for z in (8.9, 10.3)]; R.put('HideSofa0', -2.3, 13.4, 90, up=UP2, scale=.92); R.put('RockChair', 1.9, 13.6, 250, up=UP2); R.put('Starfall/GlobeBig', 2.3, 5.4, 0, up=UP2, scale=.7, solid=.7); R.put('Room/BookShelf0', -2.85, 6.0, 90, up=UP2, scale=.9, solid=.9); R.put('Sight/Stove', 2.4, 11.6, 270, up=UP2, scale=.8, solid=.8); R.rug(0, 9.6, 0, 90, 1.1, up=UP2); R.put('Room/ScrollBasket', -2.4, 7.8, 0, up=UP2)
    [R.lamp(0, UP2 + 2.6, z, WARM, 7, 1.2) for z in (6.4, 12.6)]; R.air('Starfall/QuillAir', .3, UP2 + 1.6, 9.4, 30, 'Write'); R.air('AirHat1', -.6, UP2 + 2.2, 7.0, 0, 'Drift'); moths(R, 3, (-2, 5), (2, 15), (UP2 + 1.4, UP2 + 2.8), seed=40)
    # the pilot house
    R.put('ShipWheel', 0, 5.6, 0, up=UP3); R.put('Starfall/ScopeSmall', 1.5, 6.0, 200, up=UP3, solid=.7); R.put('RockChair', -1.3, 8.6, 160, up=UP3, scale=.9); R.put('SteamBell', 1.6, 9.0, 0, up=UP3, scale=.8, solid=.6); R.lamp(0, UP3 + 2.5, 7.6, WARM, 7, 1.2); R.mark('horn', 1.6, 9.0, 180, up=UP3)


# ------------------------------------------------------------------ the private rooms in the cliff
def cliffs(L):
    """Fourteen rooms to have for your own: the game furnishes them as their owners like (dorms.py, HubDorms.cs). Here's what never changes."""
    for n in range(len(CLIFF)):
        L.group = 'Cliff%02d' % n
        with L.at(*cliff(n)):
            with L.at((0, 0, WALL_T)):
                dorms.insides(L); L.mark('dorm', (0, 0, 0), 0, n=n, house=n, floor=0, style=n % 4, paint=('#3a9a92', '#c84a3a', '#e0a030', '#5a6ad0')[n % 4]); L.put('Archrock/CliffNook%d' % (n % 2), (0, 0, 9.05), Leaf=LEAF[n % 3], Petal=BLOOM[n % 5], Glow=('#80e0ff*1', '#80ffd0*1', '#ffb0e8*1', '#ffe090*1')[n % 4], Crystal=('#66d0ff*0.8', '#ff9ae0*0.8', '#a8ffb0*0.8')[n % 3]); L.lamp((0, 1.8, 11.2), ('#80e0ff', '#80ffd0', '#ffb0e8', '#ffe090')[n % 4], 6, 1.6); L.lamp((0, 3.6, 10.4), '#ffe0c0', 5, 1.2)
            L.lamp((DOOR[0], 2.7, -1.0), LAMP, 7, 1.2); L.lamp((3.1, 2.0, -1.0), '#ffd890', 5, .8)


# What hangs on each one's walls (props_archrock6.WallThing), and the clutter its loft gathers
WALLS = dict(Store=((9, 4, 15, 8, 11, 13, 3, 0), 'shop'), Barber=((1, 14, 8, 6, 2, 10, 13, 9), 'cosy'), Saddler=((11, 5, 0, 1, 15, 8, 14, 10), 'shop'), Wand=((9, 4, 6, 7, 8, 0, 14), 'shop'), Assay=((7, 8, 9, 4, 1, 14, 6), 'shop'), Marshal=((7, 11, 14, 8, 1, 5, 0), 'shop'),
             Barn=((5, 11, 0, 10, 13, 3, 15, 6), 'barn'), Games=((12, 13, 3, 8, 6, 2, 1, 0, 5), 'cosy'), Fossil=((7, 1, 9, 14, 0, 6, 8), 'dig'), Wardrobe=((14, 10, 13, 6, 1, 8, 0, 4), 'cosy'), Kitchen=((15, 4, 12, 0, 10, 6, 14, 1), 'cosy'), Press=((7, 1, 2, 14, 9, 8, 13, 4), 'shop'),
             Bath=((), 'cosy'), Depot=((8, 7, 2, 1, 14, 9, 13, 11), 'shop'), Garden=((15, 6, 4, 0, 1), 'green'), Welcome=((2, 7, 0, 14, 11, 12, 10, 9), 'cosy'), Glass=((6, 1, 14, 0, 10), 'cosy'))


def dress(L, name, seed):
    """Its lofts and its walls, once everything else is where it goes."""
    R = L.last; picks, theme = WALLS[name]; c = (R.c.get('Paint', '#c84a3a'), R.c.get('Fabric', '#3a9a92')); R.lofts(clutter(theme, c), seed=seed); R.hang(picks, seed)
    if getattr(R, 'was', None):
        lo, hi, ok, ways = R.was; R.fill(bits(c), lo, hi, ok, [(p, w * .8) for p, w in ways], .92, 12, seed); R.rugs(3, seed)


def rooms(L, only=None):
    for k, (f, n) in enumerate(((store, 'Store'), (barber, 'Barber'), (saddler, 'Saddler'), (wandsmith, 'Wand'), (assay, 'Assay'), (marshal, 'Marshal'), (barn, 'Barn'), (games, 'Games'), (fossil, 'Fossil'), (wardrobe, 'Wardrobe'), (kitchen, 'Kitchen'), (press, 'Press'), (lodge, 0), (music, 0), (bath, 'Bath'), (depot, 'Depot'), (garden, 'Garden'), (welcome, 'Welcome'), (glass, 'Glass'), (saloon, 0), (cardroom, 0), (cabins, 0), (texas, 0), (cliffs, 0))):
        if only is None or f.__name__ in only:
            f(L); n and dress(L, n, 100 + k)
