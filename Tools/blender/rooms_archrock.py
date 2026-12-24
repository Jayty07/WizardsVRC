"""World 2's hub: the floors of the stranded steamer and of the town's rooms, with their pits, stages, lofts and stairs (floors.py draws them and says how high they are).
The steamer's are in the hub's own metres over its main deck (y 2); a room's: x along its front, 0 its middle, z in from its front wall."""
import math

from floors import Floor, disc, rect, sector

FLOORS = {}
MAIN = 2.0                                      # the steamer's main deck; its others over that
UP1, UP2, UP3 = 5.2, 9.6, 13.2                  # boiler deck, hurricane deck, the texas roof
HALF = [(2.4, -41.0), (4.6, -39.2), (6.6, -35.5), (8.0, -30), (8.5, -25), (8.5, 20), (8.1, 23.6)]          # the main deck's edge, bow to stern
DECK0 = [(0, -41.5)] + HALF + [(-x, z) for x, z in HALF[::-1]]
DECK1 = [(5.2, -29.2), (7.6, -28.2), (8.3, -25), (8.3, 23.4), (-8.3, 23.4), (-8.3, -25), (-7.6, -28.2), (-5.2, -29.2)]
DECK2 = [(0, -27.0), (4.0, -26.6), (7.0, -25.2), (7.9, -22), (7.9, 23.2), (-7.9, 23.2), (-7.9, -22), (-7.0, -25.2), (-4.0, -26.6)]
HX, HZ0, HZ1, HMID = 6.6, -22.0, 20.0, 6.1     # the deckhouse: half its width, its ends, and where the hall stops
VOID = [(-3.9, -19.4), (3.9, -19.4), (6.38, -19.4), (6.38, -11.0), (3.9, -11.0), (3.9, 1.6), (-3.9, 1.6), (-3.9, -11.0), (-6.38, -11.0), (-6.38, -19.4)]          # what's open from the hall up to the gallery


# ---- the main deck: the foredeck with its stairs, the saloon hall and its stage, the card room aft
f = FLOORS['Steam0'] = Floor(DECK0, 'tdeck', 'thull'); f.lip = .05
f.area(.04, rect(-HX + .1, HX - .1, HZ0 + .1, HMID - .1), 'tfloor'); f.area(.04, rect(-HX + .1, HX - .1, HMID + .1, HZ1 - .1), 'tfloor2')
f.area(.28, [(-HX + .1, .6), (-3.6, -.3), (0, -.7), (3.6, -.3), (HX - .1, .6), (HX - .1, HMID - .1), (-HX + .1, HMID - .1)], 'tstep')
f.area(.62, [(-HX + .1, 1.6), (-3.4, .75), (0, .4), (3.4, .75), (HX - .1, 1.6), (HX - .1, HMID - .1), (-HX + .1, HMID - .1)], 'tfloor', 'tcloth')
f.area(.40, rect(-HX + .1, -2.6, 11.4, HZ1 - .1), 'tfloor2'); f.area(.40, rect(2.6, HX - .1, 11.4, HZ1 - .1), 'tfloor2')
for q in (-1, 1):
    f.flight((q * 5.35, -19.4), (q * 5.35, -11.0), 1.95, .04, UP1, top='tstep', rail=(1, 0) if q > 0 else (0, 1)); f.flight((q * 5.9, -37.4), (q * 5.9, -28.9), 1.7, 0, UP1, top='tdeck', rail=(1, 1))
for q in (-1, 1):                               # the guard's rail, with gaps where people come aboard
    f.rail([(q * 8.4, -24.6), (q * 8.4, -7.2)], 0, .95, 'wood', .5); f.rail([(q * 8.4, -4.8), (q * 8.4, 10.8)], 0, .95, 'wood', .5); f.rail([(q * 8.4, 13.2), (q * 8.4, 19.9), (q * 8.0, 23.4), (q * 4.4, 23.4)], 0, .95, 'wood', .5)
    f.rail([(q * 2.6, -40.8), (q * 4.55, -39.1), (q * 6.5, -35.5), (q * 7.9, -30), (q * 8.4, -25.2)], 0, .95, 'wood', .5)

# ---- the boiler deck: a promenade all round, the hall's gallery, and four cabins aft
f = FLOORS['Steam1'] = Floor(DECK1, 'tdeck', 'thull'); f.base = False
f.deck(UP1, DECK1, .22, 'tdeck', 'tceil', 'twood', holes=[rect(-HX, HX, HZ0, HZ1)])
f.deck(UP1 + .02, rect(-HX, HX, HZ0, HMID), .24, 'tfloor', 'tceil', 'twood', holes=[VOID]); f.deck(UP1 + .02, rect(-HX, HX, HMID, HZ1), .24, 'tfloor2', 'tceil', 'twood')
f.rail([(-3.9, -10.7), (-3.9, 1.6), (3.9, 1.6), (3.9, -10.7)], UP1 + .02, .95, 'wood', .4); f.rail([(-6.3, -19.45), (6.3, -19.45)], UP1 + .02, .95, 'wood', .4)
for q in (-1, 1):
    f.rail([(q * 6.85, -28.5), (q * 7.5, -28.15), (q * 8.2, -25), (q * 8.2, -13.2)], UP1, .95, 'wood', .5); f.rail([(q * 8.2, -10.6), (q * 8.2, 23.3), (q * .02, 23.3)], UP1, .95, 'wood', .5)
f.rail([(-4.95, -29.1), (4.95, -29.1)], UP1, .95, 'wood', .5)

# ---- the hurricane deck: the roof garden, the lantern over the hall let into it, stairs up at the stern and on to the texas
f = FLOORS['Steam2'] = Floor(DECK2, 'tdeck', 'thull'); f.base = False
SKY = rect(-2.6, 2.6, -15.4, -1.4); HATCH = rect(-6.9, .5, 20.9, 22.5)
f.deck(UP2, DECK2, .26, 'tdeck', 'tceil', 'twood', holes=[SKY, HATCH]); f.flight((-6.8, 21.7), (.4, 21.7), 1.4, UP1, UP2, top='tdeck', rail=(1, 1))
f.rail([(-6.95, 20.85), (.55, 20.85)], UP2, .95, 'wood', .5); f.rail([(-6.95, 22.55), (.55, 22.55)], UP2, .95, 'wood', .5); f.rail([(-6.95, 20.85), (-6.95, 22.55)], UP2, .95, 'wood', .5)
f.rail([(.6, 23.1), (7.8, 23.1), (7.8, -22), (6.9, -25.1), (3.95, -26.5), (0, -26.9), (-3.95, -26.5), (-6.9, -25.1), (-7.8, -22), (-7.8, 23.1), (-7.0, 23.1)], UP2, .95, 'wood', .5)
f.flight((-4.55, 15.6), (-4.55, 9.6), 1.2, UP2, UP3, top='tdeck', rail=(1, 1))
f.deck(UP3, [(-3.8, 3.4), (3.8, 3.4), (3.8, 16.4), (-3.8, 16.4), (-3.8, 9.6), (-5.3, 9.6), (-5.3, 7.4), (-3.8, 7.4)], .24, 'tdeck', 'tceil', 'twood')
f.rail([(-5.2, 9.5), (-5.2, 7.5), (-3.75, 7.5), (-3.7, 3.5), (3.7, 3.5), (3.7, 16.3), (-3.7, 16.3), (-3.7, 9.7)], UP3, .95, 'wood', .5); [f.post(-5.1, z, UP2, UP3 - .24, .14) for z in (7.6, 9.4)]


# ================================================================== the town's rooms
def room(name):
    """An empty floor the size of a room (props_archrock.ROOMS)."""
    from props_archrock import ROOMS, SOUTH
    if name in SOUTH:
        z0, z1, d = SOUTH[name]
    else:
        q, st, z0, z1, d = ROOMS[name]
    w = (z1 - z0) / 2 - .1; f = FLOORS[name] = Floor(rect(-w, w, .02, d + .05)); f.w = w; f.d = d; return f


def pole(f, pts, y0, y1, w=.24, m='twood'):
    [f.post(x, z, y0, y1, w, m) for x, z in pts]


# ---- the General Store: a stove to sit round, a counter up a step, goods to the rafters and a gallery to fetch them from
f = room('Store'); w = f.w
f.area(.24, rect(-5.4, 5.4, 9.6, 14.05)); f.area(-.24, [(-6.0, 3.4), (-2.6, 3.4), (-2.6, 7.4), (-6.0, 7.4)], 'tfloor2')
f.deck(3.6, [(-w, 1.6), (-5.9, 1.6), (-5.9, 11.0), (5.9, 11.0), (5.9, 7.6), (w, 7.6), (w, 14), (-w, 14)], .28); f.flight((7.35, 1.5), (7.35, 7.6), 1.6, 0, 3.6, rail=(1, 0))
f.rail([(-w, 1.66), (-5.95, 1.66), (-5.95, 11.05), (5.95, 11.05), (5.95, 7.65), (6.5, 7.65)], 3.6); pole(f, [(-6.0, 1.8), (-6.0, 6.4), (-5.9, 10.9), (5.9, 10.9), (6.0, 7.8)], 0, 3.32); pole(f, [(-2.0, 11.0), (2.0, 11.0)], .24, 3.32)

# ---- the Looking Glass: chairs on a step along the mirrors, the picture-taker's stage, a loft to wait in over the dark room
f = room('Barber'); w = f.w
f.area(.30, rect(2.7, w, 1.6, 9.0), 'tfloor2'); f.area(.36, rect(-2.2, w, 10.0, 14.05), 'tfloor2', 'tcloth')
f.deck(3.5, rect(-w, -2.6, 8.4, 14), .28); f.flight((-6.95, 2.2), (-6.95, 8.4), 1.6, 0, 3.5, rail=(0, 1)); f.rail([(-6.1, 8.45), (-2.65, 8.45), (-2.65, 13.95)], 3.5); pole(f, [(-2.75, 8.6), (-2.75, 13.7)], 0, 3.22); f.wall((-w, 8.5), (-4.6, 8.5), 0, 3.2, .16, 'tpaper', 'twood'); f.wall((-2.7, 10.2), (-2.7, 14.0), 0, 3.2, .16, 'tpaper', 'twood')

# ---- the Saddler & Outfitter: a round step to be measured on, a loft of hats
f = room('Saddler'); w = f.w
f.area(.18, disc(-2.6, 5.4, 2.1, 12), 'tfloor2'); f.area(.36, disc(-2.6, 5.4, 1.5, 12), 'tfloor2'); f.area(.24, rect(-w, w, 10.4, 14.05))
f.deck(3.5, [(1.4, 6.0), (w, 6.0), (w, 14), (-w, 14), (-w, 10.6), (1.4, 10.6)], .28); f.flight((6.55, .9), (6.55, 7.0), 1.6, 0, 3.5, rail=(1, 0)); f.rail([(5.7, 6.05), (1.45, 6.05), (1.45, 10.65), (-w, 10.65)], 3.5); pole(f, [(1.55, 6.2), (1.5, 10.5)], 0, 3.22); pole(f, [(-3.4, 10.6)], .24, 3.22)

# ---- the Wandsmith's: a pit round the kiln, shelves up a ring of a gallery, a seat in the round window
f = room('Wand'); w = f.w
f.area(-.30, disc(1.6, 8.0, 3.6, 14)); f.area(-.60, disc(1.6, 8.0, 2.8, 14), 'tstep'); f.stair((-2.4, 8.0), (-1.2, 8.0), 1.6, 0, -.60)
f.deck(3.4, [(-4.2, .3), (w, .3), (w, 14), (-w, 14), (-w, 10.4), (-4.4, 10.4), (-3.4, 11.9), (3.8, 11.9), (5.2, 10.5), (5.2, 4.6), (3.9, 3.3), (-4.2, 3.3)], .26)
f.flight((-6.1, 4.4), (-6.1, 10.4), 1.5, 0, 3.4, rail=(0, 1)); f.rail([(-5.3, 10.45), (-4.42, 10.45), (-3.42, 11.92), (3.82, 11.92), (5.18, 10.5), (5.18, 4.6), (3.88, 3.32), (-4.15, 3.32), (-4.15, .35)], 3.4, .95, 'gold'); pole(f, [(-3.5, 12.0), (3.8, 12.0), (5.2, 4.7), (3.9, 3.3), (-4.1, 3.2)], 0, 3.14)

# ---- the Assay Office: a counter with a grille, the scales in the middle of a marble floor, steps down to the strong room
f = room('Assay'); w = f.w
f.area(.20, disc(0, 5.2, 2.0, 12), 'tfloor2'); f.area(-.75, rect(-w, -1.6, 10.6, 14.05), 'tstep', 'tstone'); f.stair((-4.2, 9.4), (-4.2, 11.0), 2.2, 0, -.75); f.wall((-1.6, 8.6), (-1.6, 14), 0, 3.3, .18, 'tpaper', 'twood')
f.deck(3.5, [(-w, 8.6), (w, 8.6), (w, 14), (-w, 14)], .28); f.flight((5.95, 2.4), (5.95, 8.6), 1.5, 0, 3.5, rail=(1, 0)); f.rail([(5.1, 8.65), (-w, 8.65)], 3.5, .95, 'gold'); pole(f, [(-6.7, 8.7), (-1.6, 8.7), (3.2, 8.7)], 0, 3.22)

# ---- the Marshal's: a desk up two steps, a pit by the stove, two cells and the deputies' bunks over them
f = room('Marshal'); w = f.w
f.area(.22, rect(-w, -3.0, 8.4, 14.05)); f.area(.44, rect(-w, -4.2, 9.6, 14.05), 'tfloor2'); f.area(-.40, rect(-2.0, 2.6, 5.6, 9.8), 'tfloor2'); f.stair((.3, 4.7), (.3, 5.9), 2.2, 0, -.40)
f.deck(3.3, rect(4.4, w, 5.0, 14), .28); f.flight((3.6, 13.0), (3.6, 6.9), 1.4, 0, 3.3, rail=(1, 0)); f.deck(3.3, rect(2.9, 4.4, 5.0, 6.9), .28); f.rail([(2.95, 6.9), (2.95, 5.05), (w, 5.05)], 3.3, .95, 'iron'); f.rail([(4.42, 7.0), (4.42, 13.9)], 3.3, .95, 'iron'); pole(f, [(3.0, 5.15), (4.4, 5.1)], 0, 3.02); f.wall((4.5, 9.5), (w, 9.5), 0, 3.0, .24, 'tpaper', None)

# ---- the livery barn: a stage road through the middle, stalls either side, hay lofts to climb to and a gap to jump
f = room('Barn'); w = f.w
f.area(.18, rect(-w, -7.4, 1.6, 14.05), 'tfloor2'); f.area(.18, rect(7.4, w, 1.6, 14.05), 'tfloor2'); f.area(.36, rect(-4.4, 4.4, 10.8, 14.05), 'tdeck')
f.deck(3.5, rect(-w, -7.4, 3.2, 14), .28); f.deck(3.5, rect(7.4, w, 3.2, 14), .28); f.deck(3.5, rect(-7.4, 7.4, 11.6, 14), .28); f.flight((-6.5, 5.0), (-6.5, 11.6), 1.5, 0, 3.5, rail=(0, 1)); f.flight((6.5, 5.0), (6.5, 11.6), 1.5, 0, 3.5, rail=(1, 0))
f.rail([(-w, 3.26), (-7.45, 3.26), (-7.45, 11.5)], 3.5); f.rail([(w, 3.26), (7.45, 3.26), (7.45, 11.5)], 3.5); f.rail([(-5.7, 11.65), (5.7, 11.65)], 3.5)
for q in (-1, 1):                               # stall walls under the lofts
    for z in (5.8, 8.6, 11.4):
        f.wall((q * 8.9, z), (q * w, z), .18, 1.5, .14, 'twood', 'twood')

# ---- the Sidewinder: games on three floors at once: the middle down, the sides up, a bar in the loft
f = room('Games'); w = f.w
f.area(-.36, rect(-4.8, 4.8, 3.0, 10.4), 'tfloor2'); f.stair((0, 2.1), (0, 3.3), 3.4, 0, -.36); f.area(.36, rect(-w, -5.8, 2.2, 14.05)); f.area(.36, rect(5.8, w, 2.2, 14.05))
f.deck(3.5, [(-w, 8.6), (-5.4, 8.6), (-5.4, 11.2), (5.4, 11.2), (5.4, 8.6), (w, 8.6), (w, 14), (-w, 14)], .28); f.flight((-9.9, 2.6), (-9.9, 8.6), 1.6, .36, 3.5, rail=(0, 1)); f.flight((9.9, 2.6), (9.9, 8.6), 1.6, .36, 3.5, rail=(1, 0))
f.rail([(-9.0, 8.65), (-5.42, 8.65), (-5.42, 11.25), (5.42, 11.25), (5.42, 8.65), (9.0, 8.65)], 3.5, .95, 'gold'); pole(f, [(-5.5, 8.8), (5.5, 8.8), (-5.4, 11.3), (5.4, 11.3)], .36, 3.22)

# ---- the Bone Room: the great beast lies in its dig; you go round it, over it by a plank bridge, and under its ribs
f = room('Fossil'); w = f.w
f.area(-.5, [(-9.6, 5.2), (-6.0, 3.6), (4.0, 3.4), (9.4, 5.0), (10.4, 8.4), (8.0, 11.2), (-6.0, 11.4), (-10.2, 9.0)], 'tsand', 'trock3'); f.area(-1.0, [(-8.4, 5.8), (-5.4, 4.6), (3.6, 4.4), (8.4, 5.8), (9.0, 8.2), (7.2, 10.2), (-5.4, 10.4), (-8.8, 8.6)], 'tsand', 'trock3')
f.stair((-11.2, 7.2), (-8.6, 7.2), 2.0, 0, -1.0, 'tstep', 'tstone'); f.stair((11.4, 6.8), (8.6, 6.8), 2.0, 0, -1.0, 'tstep', 'tstone'); f.area(.3, rect(-w, w, 12.2, 14.05), 'tfloor2')
[f.deck(3.5, rect(min(q * 10.6, q * w), max(q * 10.6, q * w), 1.2, 14), .28) for q in (-1, 1)]
f.flight((-4.2, 13.1), (-10.6, 13.1), 1.6, .3, 3.5, rail=(1, 0)); f.flight((4.2, 13.1), (10.6, 13.1), 1.6, .3, 3.5, rail=(0, 1)); f.deck(3.5, rect(-10.6, 10.6, 6.9, 8.1), .2, 'tdeck', 'twood', 'twood')
for z, s_ in ((6.95, 1), (8.05, -1)):
    f.rail([(-10.55, z), (10.55, z)], 3.5, .9, 'wood', .8)
for q in (-1, 1):
    f.rail([(q * w, 1.25), (q * 10.65, 1.25), (q * 10.65, 6.9)], 3.5); f.rail([(q * 10.65, 8.1), (q * 10.65, 12.3)], 3.5); pole(f, [(q * 10.7, 1.4), (q * 10.7, 6.8), (q * 10.7, 12.1)], 0, 3.22)

# ---- the Wardrobe: a runway down the middle to a great glass, dressing corners up a step, hats and wigs in the loft
f = room('Wardrobe'); w = f.w
f.area(.30, [(-1.5, 3.4), (1.5, 3.4), (1.5, 10.2), (4.6, 10.2), (4.6, 14.05), (-4.6, 14.05), (-4.6, 10.2), (-1.5, 10.2)], 'tfloor2', 'tcloth'); f.area(.24, rect(-w, -5.4, 2.4, 9.4)); f.area(.24, rect(5.4, w, 2.4, 9.4))
f.deck(3.4, [(-w, 9.4), (-4.9, 9.4), (-4.9, 14), (-w, 14)], .28); f.deck(3.4, [(w, 9.4), (4.9, 9.4), (4.9, 14), (w, 14)], .28); f.flight((-8.4, 3.6), (-8.4, 9.4), 1.5, .24, 3.4, rail=(0, 1)); f.flight((8.4, 3.6), (8.4, 9.4), 1.5, .24, 3.4, rail=(1, 0))
[f.rail([(q * 7.6, 9.45), (q * 4.95, 9.45), (q * 4.95, 13.95)], 3.4, .95, 'gold') or pole(f, [(q * 5.0, 9.6), (q * 5.0, 13.6)], 0, 3.12) for q in (-1, 1)]

# ---- Grandma Juniper's kitchen: a long table up two steps at the back, a round pit of cushions, the ovens along one side
f = room('Kitchen'); w = f.w
f.area(.24, rect(-w, 4.4, 9.4, 14.05), 'tfloor2'); f.area(.48, rect(-w, 3.2, 10.4, 14.05), 'tfloor2'); f.area(-.36, disc(-4.6, 5.4, 2.7, 12), 'tfloor2'); f.area(.18, rect(5.2, w, 3.0, 14.05), 'ttile')
f.deck(3.7, rect(-w, -1.0, 10.4, 14), .28, 'tdeck', 'tceil'); f.flight((4.6, 13.2), (-1.0, 13.2), 1.4, .24, 3.7, rail=(1, 0)); f.rail([(-w, 10.45), (-1.05, 10.45), (-1.05, 12.4)], 3.7); pole(f, [(-1.1, 10.5), (-5.0, 10.5)], .48, 3.42, .22, 'twood')

# ---- the Echo: the press thumps away in its pit, easels up in the light, papers drying over your head, a loft for the editor
f = room('Press'); w = f.w
f.area(-.40, rect(-1.6, 5.6, 6.2, 11.0), 'tfloor2'); f.stair((2.0, 5.3), (2.0, 6.5), 2.2, 0, -.40); f.area(.30, rect(-w, -3.4, 3.0, 8.0), 'tfloor2')
f.deck(3.5, [(-w, 9.6), (-2.6, 9.6), (-2.6, 12.0), (w, 12.0), (w, 14), (-w, 14)], .28); f.flight((-7.0, 3.4), (-7.0, 9.6), 1.5, .30, 3.5, rail=(0, 1)); f.rail([(-6.2, 9.65), (-2.65, 9.65), (-2.65, 12.05), (w, 12.05)], 3.5); pole(f, [(-2.7, 9.8), (3.4, 12.1)], 0, 3.22)

# ---- the Story Well: rings of steps down to a fire, books in the walls, ledges to read on at two heights
f = room('Lodge'); w = f.w
for r, h in ((5.6, -.36), (4.7, -.72), (3.8, -1.08), (2.7, -1.35)):
    f.area(h, disc(0, 8.6, r, 20), 'tstep' if r > 3 else 'tfloor2', 'tstone')
f.stair((0, 2.4), (0, 5.3), 1.8, 0, -1.08, 'tstep', 'tstone'); f.area(.36, rect(-w, w, 15.4, 20.05)); f.area(.72, rect(-w, w, 17.2, 20.05), 'tfloor2')
f.deck(3.2, [(-w, 4.0), (-4.9, 4.0), (-5.4, 8.0), (-4.9, 14.8), (4.9, 14.8), (5.4, 8.0), (4.9, 4.0), (w, 4.0), (w, 20), (-w, 20)], .26, holes=[rect(-5.4, 1.2, 17.7, 19.5)])
f.flight((-4.6, 18.6), (1.2, 18.6), 1.4, .72, 3.2, rail=(1, 1)); f.rail([(1.15, 17.65), (-5.45, 17.65), (-5.45, 19.55), (1.15, 19.55)], 3.2)
f.rail([(-w, 4.05), (-4.92, 4.05), (-5.42, 8.0), (-4.92, 14.75), (4.92, 14.75), (5.42, 8.0), (4.92, 4.05), (w, 4.05)], 3.2); pole(f, [(-5.0, 4.2), (5.0, 4.2), (-5.5, 8.0), (5.5, 8.0)], 0, 2.94)

# ---- the Singing Cave: a dance floor sunk in front of a stage, ledges along the walls
f = room('Music'); w = f.w
f.area(-.30, disc(0, 6.6, 4.4, 16), 'tfloor2'); f.area(.60, [(-6.6, 11.4), (-3.4, 10.7), (0, 10.4), (3.4, 10.7), (6.6, 11.4), (6.6, 16.05), (-6.6, 16.05)], 'tdeck', 'tcloth'); f.stair((-5.6, 9.9), (-5.6, 11.5), 1.4, 0, .60); f.stair((5.6, 9.9), (5.6, 11.5), 1.4, 0, .60)
for q in (-1, 1):
    f.area(.40, [(q * 5.8, 2.6), (q * w, 2.6), (q * w, 16.05), (q * 6.9, 16.05), (q * 6.9, 9.0), (q * 5.8, 8.4)], 'tfloor'); f.area(.80, [(q * 7.3, 3.4), (q * w, 3.4), (q * w, 9.4), (q * 7.3, 9.4)], 'tfloor')

# ---- the Hot Spring: three pools, one falling into the next
f = room('Bath'); w = f.w
f.area(.45, rect(-w, w, 11.2, 20.05), 'ttile', 'ttile'); f.area(.90, [(-6.4, 15.0), (6.4, 15.0), (7.4, 20.05), (-7.4, 20.05)], 'ttile', 'ttile'); [f.stair((q * 9.4, 10.2), (q * 9.4, 11.4), 2.6, 0, .45, 'ttile', 'ttile') for q in (-1, 1)]
POOLS = dict(warm=([(6.3 * math.cos(a) * (1 + .10 * math.sin(3 * a)), 6.4 + 3.9 * math.sin(a) * (1 + .08 * math.cos(2 * a))) for a in [k * math.tau / 22 for k in range(22)]], -.95, -.16), left=(disc(-8.8, 15.2, 2.7, 14), -.42, .32), right=(disc(8.8, 15.2, 2.7, 14), -.42, .32), top=(disc(0, 17.6, 2.3, 14), .05, .76))
for k, (P, bed, wet) in POOLS.items():          # each with a ledge to sit on, under the water
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); f.area(bed + .42, P, 'ttile', 'ttile'); f.area(bed, [(c[0] + (x - c[0]) * .76, c[1] + (z - c[1]) * .76) for x, z in P], 'ttile', 'ttile')

# ---- the Depot: a waiting room with a stove, the ticket cage, the telegraph up in the loft
f = room('Depot'); w = f.w
f.area(.18, rect(4.6, w, 6.0, 14.05), 'tfloor2'); f.area(-.24, rect(-6.6, 1.8, 5.0, 10.0), 'tfloor2'); f.deck(3.5, [(-w, 10.6), (3.8, 10.6), (3.8, 14), (-w, 14)], .28); f.flight((-10.2, 4.4), (-10.2, 10.6), 1.5, 0, 3.5, rail=(0, 1)); f.rail([(-9.4, 10.65), (3.75, 10.65), (3.75, 13.95)], 3.5); pole(f, [(-6.8, 10.8), (-1.6, 10.8), (3.7, 10.8)], 0, 3.22)

# ---- the glass garden: beds in terraces, a path that wanders up them, a pool that remembers rain
f = room('Garden'); w = f.w
f.area(.45, [(-w, 4.0), (-5.0, 4.4), (-4.2, 8.0), (-5.0, 11.6), (-2.6, 14.05), (-w, 14.05)], 'tgrass', 'tstone'); f.area(.90, [(-w, 5.6), (-6.4, 6.0), (-5.8, 9.4), (-6.4, 14.05), (-w, 14.05)], 'tgrass', 'tstone'); f.area(.45, [(w, 3.4), (5.4, 3.8), (4.8, 6.6), (5.6, 9.0), (w, 9.0)], 'tgrass', 'tstone')
f.area(.45, rect(-1.6, w, 11.0, 14.05), 'tfloor2', 'tstone'); f.stair((2.8, 9.9), (2.8, 11.2), 2.2, 0, .45, 'tstep', 'tstone'); f.area(-.5, disc(.4, 6.8, 2.2, 14), 'tbed', 'tstone')
f.deck(3.4, [(3.6, 9.4), (w, 9.4), (w, 14), (3.6, 14)], .26); f.flight((-2.0, 13.2), (3.6, 13.2), 1.4, .45, 3.4, rail=(1, 0)); f.rail([(3.65, 12.4), (3.65, 9.45), (w, 9.45)], 3.4, .95, 'iron'); pole(f, [(3.75, 9.6)], 0, 3.14)

# ---- the Visitors' Rest: a hearth in a pit, the boards up a step at the back, a loft with a view of the way out
f = room('Welcome'); w = f.w
f.area(-.36, rect(-7.0, -1.4, 4.0, 8.0), 'tfloor2'); f.area(.24, rect(-w, w, 9.0, 12.05)); f.area(.24, rect(3.6, w, 2.4, 9.0)); f.deck(3.5, rect(3.4, w, .3, 7.0), .28); f.flight((7.4, 11.6), (7.4, 7.0), 1.5, .24, 3.5, rail=(1, 1)); f.rail([(3.45, .35), (3.45, 6.95), (6.6, 6.95)], 3.5); pole(f, [(3.5, 6.8)], .24, 3.22); pole(f, [(3.5, .6)], 0, 3.22)

# ---- the Hall of Mirages: a round floor to turn on, a step up to the great glass, curtained corners
f = room('Glass'); w = f.w
f.area(-.24, disc(0, 5.4, 3.4, 16)); f.area(-.48, disc(0, 5.4, 2.6, 16), 'tfloor2'); f.area(.30, rect(-5.6, 5.6, 9.6, 12.05), 'tfloor2'); [f.area(.24, rect(min(q * 5.4, q * w), max(q * 5.4, q * w), 1.6, 8.4)) for q in (-1, 1)]; [f.wall((q * 5.5, 5.0), (q * w, 5.0), .24, 2.3, .16, 'tpaper', 'twood') for q in (-1, 1)]
