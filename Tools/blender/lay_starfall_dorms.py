"""The rim of Starfall Castle: a dorm house in every bay of the sea wall that isn't a gate, two private rooms in each, and the headlands over the tunnels.

What a room looks like inside is its owner's business (props_dorm.py has the furniture, the game swaps it), so here there's only the outside, and for
each room a mark that says where it is: mark 'dorm' at the middle of the room's front wall on its floor, +z into the room."""
import numpy as np

import lay_starfall as ls
from props_starfall import DORMS, GATE_AT, HALL, R_SEA, pt
from props_starfall4 import DOOR, FLOOR2, STAIR, WALL_T, X, Z0, Z1, SEA

ROOFS = (('Violet', '#c84a72'), ('Teal', '#e8a030'), ('Rose', '#5a6ad0'), ('Violet', '#3a9a92'), ('Rose', '#8a5cf0'))
CAPS = ('#e8604c', '#b06ad0', '#3a9ad0', '#e8a04c', '#5cb85c')


def insides(L, y):
    """What you bump into in a room, whichever furniture its owner has in it (props_dorm.py keeps every style of a thing to the same place)."""
    with L.at((0, y, Z0 + WALL_T)):
        d, w, h = DOOR
        for p, size in (((0, -.125, 2.8), (10.9, .25, 5.7)), ((0, .125, 7.35), (10.9, .75, 3.7)),                                   # the floor and the raised end
                        ((-5.35, 2.4, 4.5), (.3, 5.0, 9.3)), ((5.35, 2.4, 4.5), (.3, 5.0, 9.3)), ((0, 2.4, 9.15), (10.9, 5.0, .3)), ((0, 4.80, 4.5), (10.9, .2, 9.3)),
                        (((-5.2 + d - w / 2) / 2, 2.35, -.15), (d - w / 2 + 5.2, 4.7, .3)), (((d + w / 2 + 5.2) / 2, 2.35, -.15), (5.2 - d - w / 2, 4.7, .3)), ((d, (h + 4.7) / 2, -.15), (w, 4.7 - h, .3)),
                        ((-4.0, .78, 7.4), (2.5, .56, 2.1)), ((4.85, .90, 7.3), (.75, .80, 1.7)), ((-4.85, 1.5, 2.95), (.7, 3.0, 3.4)), ((4.72, 2.35, 2.9), (1.0, 4.7, 2.5)),          # bed, desk, shelves, hearth
                        ((-.02, .35, 2.9), (.85, .70, 2.1)), ((1.6, .35, 1.2), (.90, .70, .85)), ((0, .74, 8.68), (5.4, .48, .7))):                                       # settee, armchair, window seat
            L.box(p, size, name='Room')
        L.box((0, .20, 5.18), (3.8, .16, .92), turn=(-32.5, 0, 0), name='StairWalk')


def rim(L):
    n = 0
    for k, i in enumerate(DORMS):
        b = i * 15; style = (k * 3 + k // 4) % 4; L.group = 'Dorm%02d' % k; roof, paint = ROOFS[k % 5]
        if style == 2:
            paint = CAPS[k // 2 % 5]
        with L.at(pt(R_SEA + .4, b, HALL), b):
            L.put('Starfall/DormBase', solid=True); L.put('Starfall/DormHouse%d' % style, solid=True, Paint=paint, Roof=roof); L.put('Starfall/DormRoof%d' % style, (0, 10.7, 0), Paint=paint, Roof=roof)
            a, c, z0, z1 = STAIR; w = z1 - z0; run = a - c; import math
            L.box(((a + c) / 2 + .10, FLOOR2 / 2 + .02, (z0 + z1) / 2), (math.hypot(run, FLOOR2) + .2, .24, w), turn=(0, 0, -math.degrees(math.atan2(FLOOR2, run))), name='StairWalk')
            # rails that hold you, and the doorstep garden
            L.box(((c - X) / 2 - .05, FLOOR2 + .55, 1.08), (c + X + .1, 1.1, .12), name='Rail'); L.box((-X - .04, FLOOR2 + .55, 2.2), (.12, 1.1, 2.4), name='Rail')
            for z in (z0 + .06, z1 - .06):
                L.box(((a + c) / 2, FLOOR2 / 2 + .75, z), (math.hypot(run, FLOOR2), .9, .08), turn=(0, 0, -math.degrees(math.atan2(FLOOR2, run))), name='Rail')
            g = dict(Leaf=('#6fc04a', '#86d058', '#58a84c')[k % 3], Petal=('#ff9ac8', '#ffd070', '#c9a0ff', '#ffffff')[k % 4], Tuft='#8ed05a', Pot=paint, Paint=paint, Glow='#ffd070*1', Cap='#e8604c', Rock='#b8a8b0', Stone='Stone')
            L.put('Room/GardenBench', (-7.2, 0, 2.6), 180, 1.3, Paint=paint); ls.seats(L, (-7.2, 0, 2.6), 180, (-.45, .45), .55); L.put('Green/' + ('PotFlowers0', 'PotShrooms', 'PotFlowers1')[k % 3], (-.9, 0, 2.7), k * 40, 1.3, **g); L.put('Green/' + ('PotTopiary0', 'PotBush0', 'PotBush1')[k % 3], (-5.2, 0, 2.75), k * 60, 1.3, **g); L.put('Green/' + ('BushBloom0', 'Flowers0', 'BushBloom1')[k % 3], (4.6, 0, 2.2), k * 50, 1.1, **g); L.put(('Street/Barrel', 'Street/Crate0', 'Starfall/Heap4', 'Street/RopeCoil')[k % 4], (2.4, 0, 2.6), k * 30, 1.0, **g)
            L.put('Green/' + ('Sunflowers0', 'BushBloom0', 'Flowers1')[k % 3], (16.6, 0, 2.7), k * 30, 1.1, **g); L.put(('Starfall/Heap8', 'Starfall/WaterCan', 'Starfall/Heap5')[k % 3], (-4.7, 0, 1.6), k * 30, .9, **g) if k % 3 != 1 else None; L.put('Green/PotFlowers0', (-4.9, FLOOR2, 2.85), k * 30, 1.1, **g); L.put('Green/PotBush0', (5.0, FLOOR2, 2.9), k * 30, 1.1, **g); L.put('Room/GardenBench', (1.2, FLOOR2, 2.95), 180, 1.1, Paint=paint); ls.seats(L, (1.2, FLOOR2, 2.95), 180, (-.4, .4), .5)
            for lv, y in enumerate((0, FLOOR2)):
                insides(L, y); L.lamp((DOOR[0], y + 2.6, Z0 - 1.0), '#ffca80', 7, 1.2); L.mark('dorm', (0, y, Z0 + WALL_T), 0, n=n, house=k, floor=lv, style=style, paint=paint); n += 1
            L.lamp((9.5, 3.4, .6), '#ffd8a0', 8, .8)
    for j, b in enumerate(GATE_AT):
        L.group = 'Head%d' % j
        with L.at(pt(R_SEA + .4, b, HALL), b):
            L.put('Starfall/Headland%d' % (j % 3)); r = np.random.default_rng(j)
    return n
