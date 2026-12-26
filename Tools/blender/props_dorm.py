"""The inside of a dorm room (family Dorm): the room, and eight designs of everything in it for its owner to choose from.

Everything is modelled in the room's own frame and stands where it belongs, so the game only swaps one mesh for another: x -5.2 (left) to 5.2, z 0 (the
wall with the door) to 9 (the window over the sea), y 0 the floor, a step up to .5 from z 5.55 on, the ceiling at 4.7. The door is at x -2.9.
Places: bed (left, on the step), desk (right, on the step), shelves (left wall), hearth (right wall), seats round a rug before it, a lamp over it.
Slots the owner colours: Fabric (cloth), Timber (wood and trim), Glow (light). Styles: 0 scholar's, 1 meadow, 2 tide, 3 starlit, 4 ember, 5 frost, 6 gloam, 7 clockwork."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card, clump, flower
from props_rooms import candle, leg, open_book, paw, shelf
from props_starfall import TAU, arch_pts, mats, pt, quadz
from props_starfall2 import crescent, cushion, star5
from props_starfall3 import ball, bk, mug, paper, stuff, vial
from props_starfall4 import DOOR, SEA, cells, plate
from props_street import cog, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

F = 'Dorm'
W, D, TOP, STEP, EDGE = 5.2, 9.0, 4.7, .5, 5.55
STYLES = ('Scholar', 'Meadow', 'Tide', 'Starlit', 'Ember', 'Frost', 'Gloam', 'Clockwork')
# where things stand: place, turn
BED, DESK, STORE, HEARTH, SOFA = ((-3.95, STEP, 7.4), (0, 90, 0)), ((W, STEP, 7.3), (0, -90, 0)), ((-W, 0, 2.95), (0, 90, 0)), ((W - .008, 0, 2.9), (0, -90, 0)), ((1.5, 0, 2.9), (0, 90, 0))


def dmats(s):
    stuff(s, 99)
    s.paint('cloth', 'cloth', C(.95, .95, .95), folds=2, slot='Fabric'); s.paint('pad', 'cloth', C(.96, .96, .96), slot='Fabric', brush=.3); s.paint('padd', 'cloth', C(.70, .70, .72), slot='Fabric', brush=.3)
    for n, g in (('timb', 'x'), ('timby', 'y'), ('timbt', 't')):
        s.paint(n, 'wood', C(.97, .94, .90), grain=g, slot='Timber')
    s.paint('timbd', 'wood', C(.66, .62, .58), grain='x', slot='Timber'); s.paint('glow', 'glow', C(1, 1, 1), hot=C(1, 1, 1), slot='Glow'); s.paint('ice', 'plain', C(.74, .90, 1.0), brush=.5); s.paint('iced', 'plain', C(.50, .74, .96), brush=.5); s.paint('snow', 'plain', C(.94, .97, 1), brush=.3)
    s.paint('bone', 'plain', C(.93, .89, .78), brush=.4); s.paint('velvet', 'cloth', C(.36, .10, .24), folds=2); s.paint('copper', 'metal', C(.86, .47, .28)); s.paint('shell', 'plain', C(.98, .80, .74), brush=.5); s.paint('sand', 'plain', C(.93, .82, .60), brush=.4); s.paint('mossy', 'plain', C(.42, .62, .28), brush=.6); s.paint('barky', 'wood', C(.44, .30, .20), grain='y'); s.paint('barkt', 'wood', C(.44, .30, .20), grain='t'); s.paint('cut', 'wood', C(.88, .70, .46), grain='x')


def star(s, c, r, m='gold', t=.04, rot=(0, 0, 0), n=5):
    s.slab(star5(r, n, .45), t, m, c=c, rot=rot)


# ------------------------------------------------------------------ the room itself: each piece wears a pattern the owner picks
def _window():
    x, w, f, h = SEA; return (x - w / 2, x + w / 2, f, f + h)


@prop(F, 16, ground=None)
def DormWalls(s):
    """The four walls, their pattern by the metre (slot @Paper)."""
    mats(s, 99); dx, dw, dh = DOOR
    plate(s, (0, 0, 0), (1, 0, 0), (0, 1, 0), cells(-W, W, 1.6), cells(0, TOP, 1.6), 'tpaper', [(dx - dw / 2, dx + dw / 2, -1, dh)], (0, 0, 1), 1.0); plate(s, (0, 0, D), (1, 0, 0), (0, 1, 0), cells(-W, W, 1.6), cells(0, TOP, 1.6), 'tpaper', [_window()], (0, 0, -1), 1.0)
    for q in (-1, 1):
        plate(s, (q * W, 0, 0), (0, 0, 1), (0, 1, 0), cells(0, D, 1.6), cells(0, TOP, 1.6), 'tpaper', want=(-q, 0, 0), uv=1.0)


@prop(F, 16, ground=None)
def DormFloor(s):
    """The floor and the step up to the window, by the metre (slot @Floor)."""
    mats(s, 99); plate(s, (0, 0, 0), (1, 0, 0), (0, 0, 1), cells(-W, W, 1.6), [0, 1.4, 2.8, 4.2, 5.2, EDGE], 'tfloor', want=(0, 1, 0), uv=1.0); plate(s, (0, STEP, 0), (1, 0, 0), (0, 0, 1), cells(-W, W, 1.6), [EDGE, 6.7, 7.85, D], 'tfloor', want=(0, 1, 0), uv=1.0); quadz(s, [(-1.9, STEP / 2, 5.2), (1.9, STEP / 2, 5.2), (1.9, STEP / 2, EDGE), (-1.9, STEP / 2, EDGE)], 'tfloor', (0, 1, 0), [(-1.9, 0), (1.9, 0), (1.9, .35), (-1.9, .35)])


@prop(F, 16, ground=None)
def DormCeil(s):
    """The ceiling, by the metre (slot @Ceil)."""
    mats(s, 99); plate(s, (0, TOP, 0), (1, 0, 0), (0, 0, 1), cells(-W, W, 1.6), cells(0, D, 1.6), 'tceil', want=(0, -1, 0), uv=1.0)


@prop(F, 128, ground=None)
def DormTrim(s):
    """The woodwork: skirting, a rail to hang pictures from, beams, the door's frame, the steps' edges, the window over the sea with its cushioned seat and shelves either side of it."""
    dmats(s); dx, dw, dh = DOOR; x0, x1, y0, y1 = _window()
    for a, b in ((-W, dx - dw / 2 - .16), (dx + dw / 2 + .16, W)):
        s.box(((a + b) / 2, .13, .05), (b - a, .26, .10), 'timb')
    for q in (-1, 1):
        s.box((q * (W - .05), .13, EDGE / 2), (.10, .26, EDGE), 'timbt'); s.box((q * (W - .05), STEP + .13, (EDGE + D) / 2), (.10, .26, D - EDGE), 'timbt'); s.box((q * (W - .06), 3.45, D / 2), (.12, .12, D), 'timbt'); s.box((q * (W - .08), TOP - .10, D / 2), (.16, .20, D), 'timbt')
        s.box((q * (W + 2.3) / 2, STEP + .13, D - .05), (W - 2.3, .26, .10), 'timb')
    for z in (.06, D - .06):
        s.box((0, TOP - .10, z), (2 * W, .20, .16), 'timb')
    s.box((0, 3.45, .06), (2 * W, .12, .12), 'timb')
    for z in (1.6, 4.4, 7.2):
        s.box((0, TOP - .15, z), (2 * W, .30, .26), 'timb', bevel=.02); [s.tube(bend([(q * W, 3.55, z), (q * (W - .28), 4.1, z), (q * (W - .9), TOP - .28, z)], 4), .09, 'timbt', n=5) for q in (-1, 1)]
    for q in (-1, 1):                                                 # the door's frame
        s.box((dx + q * (dw / 2 + .10), dh / 2, .06), (.22, dh, .14), 'timby', bevel=.01)
    s.box((dx, dh + .14, .07), (dw + .62, .28, .18), 'timb', bevel=.02); star(s, (dx, dh + .15, .18), .12)
    # the step's face and lips
    for a, b in ((-W, -1.9), (1.9, W)):
        s.box(((a + b) / 2, STEP / 2 - .006, EDGE + .02), (b - a, STEP - .012, .06), 'timbd'); s.box(((a + b) / 2, STEP - .02, EDGE - .01), (b - a, .07, .12), 'timb', bevel=.01)
        s.tube([(a, STEP + .62, EDGE + .08), (b, STEP + .62, EDGE + .08)], .05, 'timb', n=5); [s.lathe([(0, 0)], 'timb') if False else s.tube([(x, STEP, EDGE + .08), (x, STEP + .22, EDGE + .08), (x, STEP + .40, EDGE + .08), (x, STEP + .60, EDGE + .08)], [.03, .05, .03, .035], 'timby', n=5) for x in np.arange(a + .25, b - .1, .36)]
    for x in (-1.9, 1.9):
        s.box((x, STEP + .38, EDGE + .08), (.16, .80, .16), 'timby', bevel=.01); ball(s, (x, STEP + .88, EDGE + .08), .11, 'gold'); quadz(s, [(x, 0, 5.2), (x, STEP / 2, 5.2), (x, STEP / 2, EDGE), (x, 0, EDGE)], 'timbd', (np.sign(x), 0, 0))
    for y, z in ((0, 5.2), (STEP / 2, EDGE)):
        s.box((0, y + STEP / 4 - .006, z + .02), (3.8, STEP / 2 - .012, .06), 'timbd'); s.box((0, y + STEP / 2 - .02, z - .01), (3.8, .06, .12), 'timb', bevel=.01)
    # the window: frame, bars, a seat along it, shelves beside
    for q in (-1, 1):
        s.box((q * (2.3 + .10), (y0 + y1) / 2, D - .07), (.24, y1 - y0 + .1, .18), 'timby', bevel=.01); s.tube([(q * .78, y0, D + .12), (q * .78, y1, D + .12)], .05, 'timby', n=4)
    s.box((0, y1 + .13, D - .07), (5.1, .28, .20), 'timb', bevel=.02); s.box((0, y0 - .02, D - .02), (4.9, .10, .34), 'timb', bevel=.01); s.tube([(-2.3, y0 + 1.75, D + .12), (2.3, y0 + 1.75, D + .12)], .045, 'timb', n=4); s.tube([(q[0], y0 + 1.75 + q[1], D + .12) for q in [(1.4 * math.cos(a), 1.0 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]], .04, 'timb', n=4)
    s.box((0, STEP + .21, D - .34), (4.5, .42, .66), 'timbd', bevel=.01); s.box((0, STEP + .43, D - .36), (4.6, .06, .74), 'timb', bevel=.01); [cushion(s, (x, STEP + .53, D - .36), 1.10, .18, .66, 'pad') for x in (-1.68, -.56, .56, 1.68)]; [cushion(s, (x, STEP + .74, D - .16), .5, .42, .16, m, (-14, a, 8)) for x, a, m in ((-2.0, 20, 'gold'), (2.0, -20, 'padd'))]; [s.box((x, STEP + .22, D - .675), (.98, .30, .02), 'timb') for x in (-1.68, -.56, .56, 1.68)]; [ball(s, (x, STEP + .24, D - .70), .03, 'gold', 5, 3) for x in (-1.68, -.56, .56, 1.68)]
    # a switch for the lights by the door: a brass moon on a plate
    s.box((-1.62, 1.35, .03), (.20, .30, .05), 'brass', bevel=.01); s.slab(crescent(.06), .03, 'gold', c=(-1.62, 1.35, .07))


@prop(F, 64, ground=None)
def DormDoor(s):
    """The door leaf, hung on its left edge (x 0 to 1.86), 2.84 high, both sides alike: planks, straps, a small round light. Slot Timber."""
    dmats(s); w, h = 1.86, 2.84
    for k in range(5):
        s.box((w * (k + .5) / 5, h / 2, 0), (w / 5 - .012, h, .09), 'timby', bevel=.01)
    for q in (-1, 1):
        [s.box((w / 2 - .06, y, q * .055), (w - .2, .13, .03), 'iron', bevel=.005) for y in (.45, h - .45)]; [ball(s, (x, y, q * .075), .03, 'iron', 5, 3) for x in (.25, .8, 1.35) for y in (.45, h - .45)]; s.ringtube((w / 2, 1.95, q * .05), .23, .045, 'gold', n=12, k=4); quadz(s, [(w / 2 + .21 * math.cos(a), 1.95 + .21 * math.sin(a), q * .052) for a in np.linspace(0, TAU, 13)[:-1]], 'glow', (0, 0, q)); s.ringtube((w - .20, 1.12, q * .09), .08, .018, 'gold', n=9, k=4); ball(s, (w - .20, 1.21, q * .07), .035, 'gold')


@prop(F, 32, ground=None, n=8)
def DormCrest(s, i):
    """What the owner hangs on the door, gold, .5 across, back to z 0: an owl, a leaf, a shell, a star, a flame, a snowflake, a bat, a cog."""
    dmats(s)
    if i == 0:
        s.blob((0, 0, .03), (.17, .22, .05), 'gold', n=9, k=4); [s.blob((q * .07, .07, .08), (.065, .065, .02), 'white', n=8, k=3) for q in (-1, 1)]; [s.blob((q * .07, .07, .10), .028, 'ink', n=6, k=3) for q in (-1, 1)]; s.spike((0, .02, .08), (0, -.05, .11), .03, 'brass', n=4, steps=1); [s.spike((q * .10, .17, .04), (q * .18, .29, .03), .05, 'gold', n=4, steps=1) for q in (-1, 1)]
    elif i == 1:
        s.slab([(0, -.22), (.13, -.06), (.16, .08), (.08, .20), (0, .26), (-.08, .20), (-.16, .08), (-.13, -.06)], .05, 'leaf' if False else 'mossy', c=(0, 0, .03)); s.tube([(0, -.28, .06), (0, .20, .07)], [.02, .008], 'gold', n=4); [s.tube([(0, y, .065), (q * .10, y + .08, .06)], .009, 'gold', n=3) for q in (-1, 1) for y in (-.10, .0, .10)]
    elif i == 2:
        [s.tube([(0, -.18, .04), (.24 * math.sin(a), -.18 + .42 * math.cos(a), .04)], [.02, .055], 'shell', n=5) for a in np.linspace(-.9, .9, 7)]; s.box((0, -.20, .04), (.16, .07, .06), 'shell', bevel=.02)
    elif i == 3:
        star(s, (0, 0, .03), .26, 'gold', .06); star(s, (0, 0, .07), .13, 'glow', .03)
    elif i == 4:
        s.slab([(0, -.24), (.14, -.16), (.17, .0), (.08, .08), (.09, .20), (0, .28), (-.04, .14), (-.15, .06), (-.16, -.10)], .05, 'gold', c=(0, 0, .03)); s.slab([(0, -.18), (.08, -.10), (.05, .02), (0, .10), (-.07, 0), (-.07, -.12)], .03, 'glow', c=(0, 0, .06))
    elif i == 5:
        [s.box((0, 0, .03), (.05, .52, .04), 'snow', rot=(0, 0, a)) for a in (0, 60, 120)]; [s.box((.17 * math.sin(math.radians(a)) + 0, .17 * math.cos(math.radians(a)), .03), (.16, .035, .035), 'iced', rot=(0, 0, -a)) for a in range(0, 360, 60)]; ball(s, (0, 0, .05), .05, 'gold')
    elif i == 6:
        s.slab([(0, -.10), (.05, -.02), (.14, -.08), (.18, .0), (.28, -.02), (.24, .14), (.08, .08), (.05, .17), (.02, .10), (-.02, .10), (-.05, .17), (-.08, .08), (-.24, .14), (-.28, -.02), (-.18, .0), (-.14, -.08), (-.05, -.02)], .05, 'plum', c=(0, 0, .03)); [ball(s, (q * .022, .07, .065), .013, 'glow', 4, 3) for q in (-1, 1)]
    else:
        cog(s, (0, 0, .03), .24, .05, 'brass', n=10, axis='z') if False else (s.slab([(r * math.cos(a), r * math.sin(a)) for k in range(10) for r, a in ((.19, TAU * (k - .25) / 10), (.25, TAU * (k - .16) / 10), (.25, TAU * (k + .16) / 10), (.19, TAU * (k + .25) / 10))], .05, 'brass', c=(0, 0, .03)), s.ringtube((0, 0, .06), .10, .025, 'gold', n=10, k=4), ball(s, (0, 0, .06), .04, 'glow'))


@prop(F, 64, ground=None)
def DormPlate(s):
    """The name board beside a dorm's door, .95 x .56, back to z 0: its owner's name is written on it by the game. Slot Timber."""
    dmats(s); s.slab([(-.48, -.22), (.48, -.22), (.52, 0), (.48, .22), (.2, .27), (0, .34), (-.2, .27), (-.48, .22), (-.52, 0)], .06, 'timb', c=(0, 0, .04)); s.box((0, 0, .075), (.84, .34, .02), 'cream', bevel=.005); [s.tube([(q * .34, .26, .04), (q * .30, .46, .02)], .012, 'iron', n=4) for q in (-1, 1)]; [ball(s, (q * .45, 0, .08), .03, 'gold', 6, 4) for q in (-1, 1)]


@prop(F, 64, ground=None)
def DormBoard(s):
    """The stylist's board inside the door, 1.9 x 1.5, back to z 0, its middle at y 0: a painter's palette for a crest, brushes in a tray. The game draws its buttons on it. Slot Timber."""
    dmats(s); s.box((0, 0, .03), (1.86, 1.46, .05), 'night', bevel=.005); s.tube([(x, y, .05) for x, y in ((-.95, -.75), (.95, -.75), (.95, .75), (-.95, .75), (-.95, -.75))], .06, 'timbt', n=4); [ball(s, (q * .95, e * .75, .06), .07, 'gold', 7, 4) for q in (-1, 1) for e in (-1, 1)]; s.slab([(.24 * math.cos(a) * (1 + .15 * math.cos(2 * a)), .16 * math.sin(a)) for a in np.linspace(0, TAU, 14)[:-1]], .04, 'timb', c=(0, .94, .05)); [ball(s, (.15 * math.cos(a), .94 + .09 * math.sin(a), .08), (.035, .035, .015), m, 6, 3) for a, m in ((.3, 'red'), (1.2, 'amber'), (2.1, 'lime'), (3.0, 'sky'), (3.9, 'plum'))]; s.box((0, -.86, .12), (1.2, .06, .20), 'timb', bevel=.01); [s.tube([(-.4 + .2 * k, -.82, .12), (-.4 + .2 * k + .03, -.60, .10)], [.012, .02], ('red', 'sky', 'gold', 'lime', 'pink')[k], n=4) for k in range(5)]


@prop(F, 64, ground=None)
def DormMirror(s):
    """The frame of the room's own mirror, 2.2 x 2.5 inside, back to z 0, its foot at y 0: a carved arch, two small lamps. Slots Timber, Glow."""
    dmats(s); P = arch_pts(0, 2.3, .04, 2.75, 'round', 8); s.tube([(x, y, .05) for x, y in P], .10, 'timbt', n=6); s.box((0, .02, .08), (2.6, .12, .26), 'timb', bevel=.02); quadz(s, [(x, y, .02) for x, y in P], 'steel', (0, 0, 1)); star(s, (0, 2.86, .08), .20); [(s.tube(bend([(q * 1.2, 1.55, .04), (q * 1.42, 1.5, .16), (q * 1.42, 1.72, .2)], 4), .025, 'gold', n=4), s.lathe([(0, 0)], 'gold') if False else ball(s, (q * 1.42, 1.84, .2), (.10, .13, .10), 'glow', 7, 5)) for q in (-1, 1)]


# ------------------------------------------------------------------ the bed
def _mattress(s, w=1.9, l=2.3, y=.42, blanket=1, pillows=2):
    s.box((0, y, .02), (w, .22, l), 'white', bevel=.05); s.blob((0, y + .16, .02 + l * .16), (w * .52, .17, l * .36), 'cloth', n=10, k=4, power=3.2); [cushion(s, (x, y + .24, -l * .36), w / 2 - .06, .22, .46, 'white', (-16, a, 0)) for x, a in (((-w / 4, 5), (w / 4, -6)) if pillows == 2 else ((0, 0),))]; s.box((0, y + .19, -l * .13), (w * 1.01, .10, .26), 'white', bevel=.03)


@prop(F, 128, n=8, ground=None)
def DormBed(s, i):
    """A bed, 2 x 2.5, its head to the left wall. 0 a four-poster with a night-sky tester, 1 a log bed under a toadstool, 2 a rowing boat, 3 a crescent moon, 4 iron with dragons at the posts, 5 a sleigh of ice, 6 a velvet one with bat's wings, 7 brass and cogs."""
    dmats(s); (bx, by, bz), bt = BED
    with s.at((bx + (0, 0, .24, .02, 0, 0, .12, 0)[i], by, bz), bt):
        if i == 0:
            _mattress(s, y=.50); s.box((0, .30, 0), (2.1, .26, 2.46), 'timbd', bevel=.02); s.slab([(-1.05, 0), (1.05, 0), (1.0, .8), (.55, 1.05), (.3, 1.3), (0, 1.36), (-.3, 1.3), (-.55, 1.05), (-1.0, .8)], .10, 'timb', c=(0, .3, -1.18)); star(s, (0, 1.24, -1.11), .16); s.box((0, .62, 1.2), (2.1, .46, .08), 'timb', bevel=.02)
            for q in (-1, 1):
                for g in (-1, 1):
                    x, z = q * 1.02, g * 1.2; s.tube([(x, 0, z), (x, .7, z), (x, .85, z), (x, 2.3, z)], [.09, .08, .055, .055], 'timbt', n=7); ball(s, (x, .78, z), .10, 'gold'); s.tube(bend([(x, 2.3, z), (x - q * .10, 1.5, z - g * .05), (x + q * .02, .4, z)], 5), [.18, .11, .06, .10, .14, .16], 'pad', n=6)
            s.box((0, 2.36, 0), (2.24, .14, 2.6), 'timb', bevel=.02); quadz(s, [(-1.05, 2.28, -1.2), (1.05, 2.28, -1.2), (1.05, 2.28, 1.2), (-1.05, 2.28, 1.2)], 'navy', (0, -1, 0)); [star(s, (x, 2.27, z), r, 'gold', .02, (90, a, 0)) for x, z, r, a in ((-.5, -.6, .12, 10), (.4, -.2, .16, 40), (-.2, .5, .10, 70), (.6, .7, .12, 5), (-.7, .1, .08, 30))]; [s.slab([(x, 0), (x + .32, 0), (x + .16, -.22)], .02, ('pad', 'gold')[k % 2], c=(0, 2.30, 1.31)) for k, x in enumerate(np.arange(-1.12, 1.0, .32))]
        elif i == 1:
            _mattress(s, y=.50)
            for q in (-1, 1):
                s.tube([(q * 1.02, .34, -1.2), (q * 1.04, .34, 1.25)], .16, 'barkt', n=7, cap0='cut', cap1='cut'); [s.tube([(q * 1.04, 0, z), (q * 1.04, .72 if z > 0 else 1.0, z)], .13, 'barky', n=7, cap1='cut') for z in (-1.2, 1.2)]
            [s.tube([(-1.0, y, 1.2), (1.0, y, 1.2)], .09, 'barkt', n=6) for y in (.38, .60)]; s.tube([(0, 0, -1.22), (.03, 1.2, -1.24), (0, 1.9, -1.2)], [.30, .24, .22], 'white', n=9); s.rings([s.ring((0, y, -.95), a, b, 14) for y, a, b in ((1.78, .5, .4), (1.70, 1.35, 1.0), (1.82, 1.50, 1.10), (2.2, 1.25, .92), (2.52, .7, .52), (2.62, .1, .1))], 'pad', crease=60, cap0='white'); [s.blob((x, y, z), (.17, .06, .15), 'white', n=7, k=3, rot=(a, 0, b)) for x, y, z, a, b in ((-.8, 2.33, -.75, 20, 25), (.1, 2.50, -.55, 28, 0), (.85, 2.25, -.9, 0, -30), (-.2, 2.56, -1.2, -10, 5), (.45, 2.42, -.35, 34, -12))]
            [clump(s, (x, y, z), .28, n=6, b=3) for x, y, z in ((-1.04, 1.0, -1.2), (1.04, .72, 1.2), (-1.04, .72, 1.2))]; [flower(s, (x, .74, 1.22), .20, .07, k % 3) for k, x in enumerate((-.9, 1.0))]; [ball(s, (x, 1.66, z), .04, 'glow', 5, 3) for x, z in ((-.7, -.6), (0, -.35), (.7, -.7))]
        elif i == 2:
            Z = np.linspace(-1.35, 1.45, 8); wd = [.80, 1.0, 1.08, 1.10, 1.08, .95, .62, .06]; kn = [.95, .82, .74, .70, .72, .82, 1.0, 1.35]
            for k in range(7):
                for q in (-1, 1):
                    a0, a1, b0, b1 = (q * wd[k], kn[k], Z[k]), (q * wd[k + 1], kn[k + 1], Z[k + 1]), (q * wd[k] * .62, .10, Z[k]), (q * wd[k + 1] * .62, .12 + (.3 if k == 6 else 0), Z[k + 1]); quadz(s, [a0, a1, b1, b0], ('timb', 'timbd')[k % 2] if False else 'timb', (q, -.3, 0)); quadz(s, [a0, a1, b1, b0], 'timbd', (-q, .3, 0))
            [s.tube([(q * w_, y, z) for w_, y, z in zip(wd, kn, Z)], .055, 'gold', n=5) for q in (-1, 1)]; [quadz(s, [(-.80, .95, -1.35), (.80, .95, -1.35), (.5, .10, -1.35), (-.5, .10, -1.35)], 'timb', (0, 0, e)) for e in (-1, 1)]; _mattress(s, 1.62, 2.15, .52); s.tube([(0, .5, -1.38), (0, 3.0, -1.38)], [.07, .045], 'timbt', n=6); s.tube([(-.95, 2.7, -1.30), (.95, 2.7, -1.30)], .035, 'timbt', n=5)
            for a in range(4):
                for b in range(3):
                    f = lambda u, v: (lerp(-.92, .92, u) * (1 - .12 * math.sin(v * math.pi)), 2.68 - 1.25 * v, -1.28 + .30 * math.sin(v * math.pi) * math.sin(.3 + u * 2.5)); u0, u1, v0, v1 = a / 4, (a + 1) / 4, b / 3, (b + 1) / 3; [quadz(s, [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)], 'pad', (0, 0, e)) for e in (-1, 1)]
            s.slab([(0, 0), (.5, -.14), (0, -.30)], .02, 'red', c=(0, 3.02, -1.38), rot=(0, 20, 0)); [s.box((q * .55, .06, z), (.12, .16, .5), 'timbd') for q in (-1, 1) for z in (-.8, .7)]; s.ringtube((.0, .62, 1.42), .0, .0, 'gold', n=4, k=3) if False else s.ringtube((1.13, .62, .5), .20, .055, 'white', n=10, k=5, rot=(0, 90, 0)); s.tube(bend([(-1.12, .74, -.2), (-1.2, .3, 0), (-1.12, .2, .4), (-1.18, .5, .6)], 6), .03, 'rope', n=5)
        elif i == 3:
            P = crescent(1.45, .34, 15)
            for q in (-1, 1):
                s.slab([(y, z) for z, y in P], .16, 'gold', c=(q * .98, 1.25, .1), rot=(0, -90, 90)) if False else s.slab([(x, y) for x, y in [(1.32 * math.sin(a), -1.32 * math.cos(a)) for a in np.linspace(-1.75, 1.75, 13)] + [(1.12 * math.sin(a) * .98, -1.02 * math.cos(a) + .06) for a in np.linspace(1.62, -1.62, 11)]], .10, 'gold', c=(q * 1.0, 1.45, .05), rot=(0, 90, 0))
            for a, b in zip(np.linspace(-1.3, 1.3, 9), np.linspace(-1.3, 1.3, 9)[1:]):
                f = lambda t, r: (r * math.sin(t), 1.45 - r * math.cos(t)); (z0, y0), (z1, y1) = f(a, 1.24), f(b, 1.24); quadz(s, [(-.98, y0, .05 + z0), (.98, y0, .05 + z0), (.98, y1, .05 + z1), (-.98, y1, .05 + z1)], 'timb', (0, y0 - 1.45, z0 + z1)); quadz(s, [(-.98, y0 + .02, .05 + z0 * .98), (.98, y0 + .02, .05 + z0 * .98), (.98, y1 + .02, .05 + z1 * .98), (-.98, y1 + .02, .05 + z1 * .98)], 'padd', (0, 1.45 - y0, -(z0 + z1)))
            s.blob((0, .52, .02), (.95, .24, .98), 'white', n=10, k=4, power=3); s.blob((0, .66, .32), (.96, .18, .72), 'cloth', n=10, k=4, power=3); [cushion(s, (x, .84, -.72), .84, .24, .46, 'white', (-32, a, 0)) for x, a in ((-.44, 6), (.44, -6))]; [star(s, (x, .78, .98), .15, 'gold', .04, (-30, 0, a)) for x, a in ((-.5, 10), (.45, -12))]
            [s.tube([(q * 1.0, 1.45 + 1.32 * math.cos(1.75) * -1, .05 + g * 1.30), (q * .7, TOP - STEP, .05 + g * .5)], .018, 'gold', n=3) for q in (-1, 1) for g in (-1, 1)]; [s.box((q * .8, .08, z), (.20, .16, .5), 'timbd', bevel=.02) for q in (-1, 1) for z in (-.3, .4)]; [star(s, (x, y, z), r, 'glow', .04, (0, 90, 0)) for x, y, z, r in ((-1.08, 2.0, .5, .14), (1.08, 2.0, .5, .14), (1.08, 1.7, .9, .09), (-1.08, 1.7, .9, .09))]
        elif i == 4:
            _mattress(s, y=.52); s.box((0, .34, 0), (2.0, .10, 2.4), 'iron')
            for q in (-1, 1):
                s.tube([(q * 1.02, .34, -1.2), (q * 1.02, .34, 1.2)], .05, 'iron', n=5)
                for g, h_ in ((-1, 1.5), (1, .95)):
                    x, z = q * 1.02, g * 1.2; s.tube([(x, 0, z), (x, h_, z)], .055, 'iron', n=6); paw(s, (x, 0, z), .09, 'gold'); s.tube(bend([(x, h_, z), (x, h_ + .16, z + .02), (x, h_ + .24, z + .16)], 3), [.055, .065, .075, .07], 'red', n=6); s.blob((x, h_ + .24, z + .20), (.075, .065, .11), 'red', n=7, k=4); s.spike((x, h_ + .22, z + .26), (x, h_ + .19, z + .40), .05, 'red', n=5, steps=1); [s.spike((x + e * .04, h_ + .29, z + .15), (x + e * .08, h_ + .40, z + .04), .025, 'gold', n=4, steps=1) for e in (-1, 1)]; [ball(s, (x + e * .055, h_ + .27, z + .25), .018, 'glow', 4, 3) for e in (-1, 1)]
            for z, y0, y1 in ((-1.2, .55, 1.42), (1.2, .45, .86)):
                s.tube(bend([(-1.0, y1, z), (0, y1 + (.36 if z < 0 else .12), z), (1.0, y1, z)], 7), .04, 'iron', n=5); s.tube([(-1.0, y0, z), (1.0, y0, z)], .03, 'iron', n=4); [s.tube([(x, y0, z), (x, y1 + (.36 if z < 0 else .12) * .5 * (1 - x * x) * 1.6, z)], .022, 'iron', n=4) for x in np.linspace(-.75, .75, 7)]
            s.slab([(0, -.22), (.16, -.12), (.18, .04), (.08, .10), (.10, .24), (0, .36), (-.05, .18), (-.17, .08), (-.17, -.10)], .05, 'gold', c=(0, 1.26, -1.16)); s.slab([(0, -.15), (.09, -.07), (.05, .06), (0, .16), (-.08, .02), (-.08, -.10)], .03, 'glow', c=(0, 1.26, -1.12)); s.box((0, .30, 1.62), (1.5, .44, .50), 'timb', bevel=.03); s.box((0, .55, 1.62), (1.56, .10, .56), 'iron', bevel=.02)
        elif i == 5:
            _mattress(s, 1.8, 2.1, .56)
            for q in (-1, 1):
                pr = [(-1.45, 1.62), (-1.28, 1.72), (-1.12, 1.5), (-1.02, 1.0), (-.7, .72), (0, .60), (.7, .68), (1.0, .86), (1.2, 1.12), (1.38, 1.06), (1.35, .82), (1.1, .42), (0, .28), (-1.0, .34), (-1.25, .8)]; s.slab([(z, y) for z, y in pr], .14, 'ice', c=(q * .98, 0, 0), rot=(0, -90, 0)); s.tube(bend([(q * .98, .06, -1.3), (q * .98, .04, .9), (q * .98, .12, 1.4), (q * .98, .42, 1.62)], 7), .055, 'steel', n=5); [s.tube([(q * .98, .06, z), (q * .98, .34, z)], .045, 'steel', n=5) for z in (-.8, .0, .8)]
            for z, y0, y1, c_ in ((-1.18, .4, 1.6, 'iced'), (1.12, .36, .98, 'iced')):
                s.box((0, (y0 + y1) / 2, z), (1.86, y1 - y0, .10), c_, bevel=.02); [s.gem((x, y1 + .02, z), .09 + .03 * (k % 2), .5 + .22 * (1 - abs(x)) * (z < 0), 'ice', n=5) for k, x in enumerate(np.linspace(-.8, .8, 7 if z < 0 else 5))]
            [s.box((0, 1.1, -1.11), (.05, .7, .03), 'snow', rot=(0, 0, a)) for a in (0, 60, 120)]; ball(s, (0, 1.1, -1.10), .06, 'glow'); s.blob((0, .84, .95), (.9, .10, .22), 'snow', n=9, k=3); [s.spike((x, .40, 1.17), (x, .40 - h_, 1.18), .035, 'ice', n=4, steps=1) for x, h_ in zip(np.linspace(-.8, .8, 9), (.2, .3, .16, .26, .34, .2, .3, .18, .24))]
        elif i == 6:
            s.rings([[(q * a, y, z) for q, z in ((-1, -1.25), (-1, 1.0), (-.62, 1.32), (.62, 1.32), (1, 1.0), (1, -1.25))] for y, a in ((.04, .92), (.14, 1.0), (.46, 1.04), (.52, 1.0))], 'timbd', crease=20); _mattress(s, 1.74, 2.2, .56); [s.blob((q * 1.02, .30, z), .035, 'gold', n=6, k=3) for q in (-1, 1) for z in np.linspace(-1.1, .9, 7)]
            for q in (-1, 1):          # the wings
                T = [(0, 1.3), (.45, 2.1), (.95, 2.35), (1.35, 2.2), (1.25, 1.75), (1.32, 1.35), (1.0, 1.2), (.95, .8), (.55, .95), (0, .5)]; s.slab([(q * x, y) for x, y in T], .07, 'velvet', c=(0, 0, -1.26)); [s.tube(bend([(q * .06, 1.1, -1.20), (q * (x + .06) * .6, (1.1 + y) / 2 + .2, -1.18), (q * x, y, -1.2)], 4), [.04, .034, .028, .02, .012], 'gold', n=4) for x, y in ((.45, 2.1), (.95, 2.35), (1.35, 2.2), (1.32, 1.35))]
            s.slab([(0, 0), (.24, .2), (.20, .5), (0, .72), (-.20, .5), (-.24, .2)], .12, 'pad', c=(0, 1.0, -1.18)); s.blob((0, 1.88, -1.16), (.15, .15, .10), 'timbd', n=8, k=4); [s.spike((q * .09, 1.98, -1.16), (q * .15, 2.22, -1.18), .05, 'timbd', n=4, steps=1) for q in (-1, 1)]; [ball(s, (q * .055, 1.90, -1.07), .025, 'glow', 5, 3) for q in (-1, 1)]; [candle(s, (q * 1.0, .52, 1.06), .30, .045, 'gold') for q in (-1, 1)]; [s.tube(bend([(-.9 + .45 * k, .50, 1.20 + .10 * (k in (1, 2, 3))), (-.68 + .45 * k, .38, 1.26 + .1 * (k in (0, 1, 2, 3))), (-.45 + .45 * k, .50, 1.20 + .10 * (k in (0, 1, 2)))], 4), .02, 'gold', n=4) for k in range(4)]
        else:
            _mattress(s, y=.54)
            for q in (-1, 1):
                s.tube([(q * 1.02, .36, -1.2), (q * 1.02, .36, 1.2)], .06, 'copper', n=6); [(s.tube([(q * 1.02, 0, z), (q * 1.02, h_, z)], .065, 'brass', n=7), ball(s, (q * 1.02, h_ + .06, z), .10, 'brass'), s.belt((q * 1.02, h_ * .55, z), .08, .08, .06, .02, 'copper', n=8)) for z, h_ in ((-1.2, 1.55), (1.2, 1.0))]
            for (x, y, z, r, n, m) in ((-.42, 1.18, -1.2, .46, 12, 'brass'), (.36, 1.40, -1.18, .34, 10, 'copper'), (.62, .86, -1.2, .26, 8, 'steel'), (-.35, .72, 1.22, .24, 8, 'copper'), (.20, .74, 1.2, .30, 10, 'brass')):
                with s.at((x, y, z)):
                    s.slab([(q_ * math.cos(a), q_ * math.sin(a)) for k in range(n) for q_, a in ((r * .82, TAU * (k - .25) / n), (r, TAU * (k - .15) / n), (r, TAU * (k + .15) / n), (r * .82, TAU * (k + .25) / n))], .06, m); s.ringtube((0, 0, .04), r * .5, .03, m, n=10, k=4); ball(s, (0, 0, .03), r * .18, 'gold')
            [s.tube([(-1.0, y, z), (1.0, y, z)], .04, 'brass', n=5) for y, z in ((1.5, -1.2), (.62, -1.2), (.95, 1.2), (.50, 1.2))]; s.lathe([(0, 0)], 'brass') if False else s.tube(bend([(1.02, 1.6, -1.2), (1.05, 2.1, -1.1), (.8, 2.25, -.8)], 5), .03, 'copper', n=5); s.lathe([(0, 0)], 'brass') if False else s.spike((.74, 2.06, -.74), (.80, 2.30, -.80), .19, 'brass', n=9, steps=1); ball(s, (.74, 2.06, -.74), .08, 'glow')
            with s.at((-1.10, .72, .3), (0, -90, 0)):
                s.lathe([(0, 0)], 'white') if False else s.ringtube((0, 0, .02), .15, .03, 'brass', n=12, k=4); quadz(s, [(.14 * math.cos(a), .14 * math.sin(a), .02) for a in np.linspace(0, TAU, 13)[:-1]], 'white', (0, 0, 1)); s.box((.03, .03, .035), (.02, .12, .01), 'red', rot=(0, 0, -40))


# ------------------------------------------------------------------ the desk
def _clutter(s, i, y=.76):
    bk(s, (-.62, y, .30), .22, .06, .30, 'b%d' % (i % 7), 12); bk(s, (-.61, y + .06, .30), .20, .05, .27, 'b%d' % ((i + 3) % 7), -8); paper(s, (.02, y, .46), yaw=8); paper(s, (.20, y + .003, .42), yaw=-14); s.lathe([(0, 0)], 'navy') if False else None
    with s.at((.42, y, .24)):
        s.lathe([(.05, 0), (.055, .05), (.03, .075), (.034, .085)], 'navy', n=7)
    s.tube([(.42, y + .05, .24), (.47, y + .22, .26), (.55, y + .36, .27)], [(0, .004), (.5, .03), (1, .006)], ('white', 'lime', 'sky', 'amber', 'red', 'white', 'char', 'tan')[i], n=5, flat=(1, .3))


def _seat(s, i, at=(0, 0, 1.18), back=True):
    """The desk's chair, facing the desk (-z)."""
    with s.at(at, (0, 180, 0)):
        if i == 1:
            s.lathe([(.22, 0), (.17, .10), (.16, .34), (.24, .44)], 'barky', n=9, cap1='cut'); s.rings([s.ring((0, y, 0), q, q, 10) for y, q in ((.40, .20), (.38, .32), (.47, .33), (.56, .22), (.58, .05))], 'pad', crease=60)
        elif i == 3:
            s.tube([(0, .02, 0), (0, .42, 0)], [.05, .04], 'gold', n=6); s.lathe([(.26, 0), (.22, .04), (.05, .07)], 'gold', n=9); s.slab(star5(.36, 5, .62), .10, 'pad', c=(0, .47, 0), rot=(90, 0, 0))
        else:
            fr = ('timbt', '', 'timbt', '', 'iron', 'ice', 'timbt', 'brass')[i]; [s.tube([(q * .20, .44, g * .18), (q * .23, 0, g * .22)], [.030, .024], fr, n=5) for q in (-1, 1) for g in (-1, 1)]; s.box((0, .44, 0), (.50, .06, .48), ('timb', '', 'timb', '', 'iron', 'iced', 'timbd', 'copper')[i], bevel=.02); cushion(s, (0, .50, .0), .46, .10, .44, 'pad'); [s.tube(bend([(q * .21, .44, -.20), (q * .22, .8, -.26), (q * .20, 1.12, -.32)], 3), .028, fr, n=5) for q in (-1, 1)]
            if i in (0, 2, 4, 7):
                [s.box((0, y, -.24 - .10 * (y - .6)), (.42, .09, .03), ('timb', '', 'timb', '', 'iron', '', '', 'copper')[i], bevel=.01) for y in (.70, .90, 1.08)]
            else:
                s.slab([(-.24, 0), (.24, 0), (.26, .5), (.12, .62), (0, .56 if i == 5 else .72), (-.12, .62), (-.26, .5)], .05, ('', '', '', '', '', 'ice', 'velvet', '')[i], c=(0, .56, -.27), rot=(-8, 0, 0))


@prop(F, 128, n=8, ground=None)
def DormDesk(s, i):
    """A desk against the right wall, with its chair: 0 a roll-top with an owl, 1 a tree stump with a bough over it, 2 a chart table on barrels, 3 a star table with a telescope, 4 an anvil and a slab, 5 a block of ice, 6 a writing desk on claws, 7 a workbench with a vice."""
    dmats(s)
    with s.at(*DESK):
        if i == 0:
            s.box((0, .72, .38), (1.8, .08, .76), 'timb', bevel=.02); [s.box((q * .66, .36, .38), (.44, .64, .66), 'timbd', bevel=.02) for q in (-1, 1)]; [(s.box((q * .66, y, .72), (.36, .16, .03), 'timb', bevel=.01), ball(s, (q * .66, y, .75), .025, 'gold', 5, 3)) for q in (-1, 1) for y in (.16, .36, .56)]; s.box((0, .98, .10), (1.8, .44, .20), 'timbd', bevel=.02); [s.box((x, .98, .205), (.03, .40, .03), 'timb') for x in (-.86, -.43, 0, .43, .86)]; [s.box((x + .10 * k, .92, .19), (.06, .26, .06), 'b%d' % ((k + j) % 7)) for j, x in enumerate((-.78, .10)) for k in range(4)]; s.box((0, 1.23, .14), (1.86, .06, .32), 'timb', bevel=.01); _clutter(s, 0)
            with s.at((.62, 1.26, .14)):
                s.blob((0, .16, 0), (.10, .15, .09), 'wtan', n=8, k=5); s.blob((0, .34, .02), (.09, .085, .08), 'wtan', n=8, k=4); [ball(s, (q * .04, .35, .085), (.034, .036, .012), 'gold', 6, 3) for q in (-1, 1)]; [ball(s, (q * .04, .35, .096), .014, 'ink', 4, 3) for q in (-1, 1)]; s.spike((0, .32, .09), (0, .28, .12), .016, 'gold', n=4, steps=1)
        elif i == 1:
            s.lathe([(.86, 0), (.62, .10), (.55, .34), (.66, .64), (.74, .72)], 'barky', n=12, sx=1.15, sz=.62) if False else None
            with s.at((0, 0, .44)):
                s.lathe([(.80, 0), (.60, .12), (.54, .36), (.62, .62), (.72, .72)], 'barky', n=12, cap1='cut', sx=1.2, sz=.62); s.ringtube((0, .725, 0), .30, .012, 'barkt', n=14, k=3, rot=(90, 0, 0), sx=1.3, sy=.7); [s.tube(bend([(q * .55, .16, .2), (q * .9, .06, .30), (q * 1.05, .0, .40)], 4), [.13, .11, .09, .06, .03], 'barkt', n=6) for q in (-1, 1)]
            s.tube(bend([(-.72, .5, .1), (-.85, 1.4, .10), (-.35, 1.95, .16), (.55, 1.9, .26)], 8), [.13, .11, .10, .09, .08, .07, .06, .05, .03], 'barkt', n=6); [clump(s, (x, y, .22), .30, n=6, b=3) for x, y in ((-.55, 1.8), (0, 1.98), (.5, 1.9))]; s.tube([(.3, 1.9, .24), (.3, 1.62, .24)], .010, 'rope', n=3); ball(s, (.3, 1.52, .24), (.09, .12, .09), 'glow', 7, 4); _clutter(s, 1, .73)
        elif i == 2:
            s.box((0, .74, .40), (1.86, .07, .80), 'timb', bevel=.02); [(s.lathe([(0, 0)], 'wood') if False else s.tube([(q * .60, 0, .40), (q * .60, .20, .40), (q * .60, .52, .40), (q * .60, .72, .40)], [.24, .30, .30, .24], 'woodt', n=10), [s.belt((q * .60, y, .40), .295, .295, .05, .015, 'iron', n=10) for y in (.20, .54)]) for q in (-1, 1)]; paper(s, (.05, .78, .44), .74, .52, 6, 'tan', .02); s.tube([(-.75, .82, .16), (-.25, .82, .10)], .04, 'page', n=7)
            with s.at((.70, .78, .22)):
                s.lathe([(.10, 0), (.12, .02), (.03, .05), (.03, .14)], 'brass', n=9); ball(s, (0, .28, 0), .15, 'blue', 10, 6); [ball(s, (.13 * math.cos(a) * math.cos(b), .28 + .13 * math.sin(b), .13 * math.sin(a) * math.cos(b)), (.05, .04, .05), 'lime', 5, 3) for a, b in ((1.2, .3), (2.4, -.2), (.4, -.5), (4.0, .4))]; s.ringtube((0, .28, 0), .18, .012, 'brass', n=12, k=4)
            [s.box((x, 1.36, .10), (.06, .04, .20), 'timb') for x in (-.7, .1)]; s.box((-.3, 1.40, .12), (1.2, .04, .24), 'timb', bevel=.01); s.blob((-.62, 1.50, .13), (.12, .09, .08), 'shell', n=8, k=4); s.lathe([(0, 0)], 'glass') if False else vial(s, (-.30, 1.42, .13), 'glass', .06, .24); s.slab(star5(.12, 5, .5), .04, 'coral', c=(.05, 1.52, .12), rot=(-14, 0, 12))
        elif i == 3:
            s.tube([(0, .05, .42), (0, .70, .42)], [.10, .07], 'timbt', n=8); s.lathe([(0, 0)], 'gold') if False else s.rings([s.ring((0, y, .42), q, q, 10) for y, q in ((0, .42), (.05, .38), (.09, .10))], 'timb', crease=30); s.rings([[(x * a, y, .42 + z * a * .52) for x, z in star5(1.02, 6, .74)] for y, a in ((.70, .96), (.72, 1), (.77, 1), (.785, .97))], 'timb', crease=20, cap1='navy'); s.rings([[(x * a, y, .42 + z * a * .52) for x, z in star5(1.02, 6, .74)] for y, a in ((.735, 1.02), (.762, 1.02))], 'gold', crease=20, cap0=False, cap1=False); _clutter(s, 3, .79)
            with s.at((.62, .79, .22), (0, 200, 0)):
                [s.tube([(0, .26, 0), (.13 * math.cos(a), 0, .13 * math.sin(a))], .012, 'brass', n=4) for a in (0, 2.1, 4.2)]; s.tube([(0, .24, -.22), (0, .34, .05), (0, .44, .32)], [.035, .045, .06], 'brass', n=8, cap1='sky'); s.belt((0, .38, .16), .06, .06, .03, .01, 'gold', n=8)
            [star(s, (x, y, .05), r, 'glow', .03, (0, 0, a)) for x, y, r, a in ((-.7, 1.5, .14, 10), (-.2, 1.85, .10, 30), (.35, 1.6, .13, 0), (.8, 1.95, .09, 20))]; [s.tube([a, b], .008, 'gold', n=3) for a, b in (((-.7, 1.5, .04), (-.2, 1.85, .04)), ((-.2, 1.85, .04), (.35, 1.6, .04)), ((.35, 1.6, .04), (.8, 1.95, .04)))]
        elif i == 4:
            s.box((0, .70, .40), (1.84, .10, .78), 'stone', bevel=.03); [s.rings([[(q * .62 + a * w, y, .40 + b * w * .9) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .26), (.14, .24), (.30, .14), (.50, .14), (.65, .22))], 'iron', crease=20) for q in (-1, 1)]; _clutter(s, 4, .76); s.box((.72, .80, .52), (.30, .08, .16), 'iron', bevel=.02) if False else None
            with s.at((.68, .75, .30), (0, -20, 0)):
                s.box((0, .04, 0), (.22, .08, .14), 'iron', bevel=.01); s.box((0, .11, 0), (.10, .08, .10), 'iron'); s.box((0, .19, 0), (.34, .09, .13), 'steel', bevel=.01); s.spike((.17, .19, 0), (.32, .20, 0), .05, 'steel', n=5, steps=1); s.tube([(-.12, .27, -.05), (.10, .31, .10)], .012, 'wood', n=4); s.box((-.14, .27, -.06), (.07, .06, .10), 'iron', bevel=.005)
            s.box((0, 1.50, .06), (1.6, .10, .08), 'timb', bevel=.01); [(s.tube([(x, 1.50, .10), (x, 1.36, .14)], .012, 'iron', n=3), s.tube([(x, 1.38, .13), (x, 1.02, .12)], .014, 'wood', n=4), s.box((x, 1.02, .12), (.14, .10, .05), m, bevel=.01)) for x, m in ((-.6, 'steel'), (-.3, 'iron'), (0, 'copper'), (.3, 'steel'))]; s.tube([(.62, 1.44, .14), (.62, 1.02, .14)], [.05, .02], 'flame', n=6) if False else ball(s, (.62, 1.36, .12), (.09, .12, .07), 'glow', 7, 4)
        elif i == 5:
            s.rings([[(a * w, y, .40 + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((.62, .84, .34), (.70, .94, .40), (.78, .92, .38))], 'ice', crease=20); [s.gem((x, .30, z), .16, .92, 'iced', n=6, rot=(a, 0, b)) for x, z, a, b in ((-.66, .22, 6, 8), (-.62, .60, -6, 6), (.66, .22, 6, -8), (.62, .60, -6, -6))]; [s.spike((x, .64, .78), (x, .64 - h_, .78), .03, 'ice', n=4, steps=1) for x, h_ in zip(np.linspace(-.8, .8, 9), (.16, .24, .12, .2, .26, .14, .22, .12, .18))]; _clutter(s, 5, .78)
            with s.at((.70, .78, .26)):          # a snow globe with a castle in it
                s.lathe([(.11, 0), (.12, .05), (.09, .08)], 'steel', n=9); s.blob((0, .11, 0), (.09, .03, .09), 'snow', n=8, k=3); s.tube([(0, .11, 0), (0, .20, 0)], .03, 'cream', n=5); s.spike((0, .20, 0), (0, .28, 0), .045, 'red', n=5, steps=1); s.ringtube((0, .19, 0), .13, .008, 'white', n=12, k=3); s.ringtube((0, .19, 0), .13, .008, 'white', n=12, k=3, rot=(0, 90, 0))
            [s.gem((x, 1.36, .10), .10, h_, 'ice', n=5) for x, h_ in ((-.8, .5), (-.62, .8), (.64, .7), (.82, .45))]; s.box((0, 1.30, .11), (1.3, .05, .22), 'iced', bevel=.01); [s.box((-.45 + .10 * k, 1.44, .12), (.07, .24 + .03 * (k % 3), .15), 'b%d' % (k % 7)) for k in range(6)]; ball(s, (.35, 1.42, .12), .09, 'glow', 8, 5)
        elif i == 6:
            s.box((0, .72, .36), (1.7, .07, .70), 'timbd', bevel=.02); [leg(s, (q * .72, .68, .36 + g * .24), (q * .80, 0, .36 + g * .30), .05) for q in (-1, 1) for g in (-1, 1)]; s.box((0, .60, .36), (1.5, .16, .58), 'timbd', bevel=.02); [ball(s, (x, .60, .66), .03, 'gold', 5, 3) for x in (-.4, .4)]; s.slab([(-.8, 0), (.8, 0), (.86, .5), (.5, .66), (.3, .95), (0, .78), (-.3, .95), (-.5, .66), (-.86, .5)], .06, 'timbd', c=(0, .76, .05)); s.slab([(-.34, .1), (.34, .1), (.30, .5), (0, .64), (-.30, .5)], .03, 'velvet', c=(0, .76, .09)); _clutter(s, 6, .76)
            with s.at((.62, .76, .22)):
                s.blob((0, .12, 0), (.10, .11, .12), 'bone', n=9, k=5); s.box((0, .035, .05), (.10, .06, .09), 'bone', bevel=.01); [ball(s, (q * .04, .11, .105), (.026, .03, .015), 'ink', 6, 3) for q in (-1, 1)]; candle(s, (0, .22, 0), .16, .035)
            [candle(s, (-.74 + .11 * k, .76, .16 + .05 * (k % 2)), .20 + .08 * (k % 2), .032) for k in range(3)]
        else:
            s.box((0, .70, .40), (1.86, .12, .80), 'timb', bevel=.02); [s.box((q * .78, .34, .40 + g * .28), (.13, .66, .13), 'timby') for q in (-1, 1) for g in (-1, 1)]; s.box((0, .20, .40), (1.5, .06, .60), 'timbd'); [s.box((x, .36, .40), (.34, .26, .34), m, bevel=.02) for x, m in ((-.4, 'copper'), (.1, 'wood'))]; _clutter(s, 7, .77); s.box((.70, .84, .70), (.18, .16, .14), 'iron', bevel=.02); s.box((.70, .84, .84), (.18, .16, .05), 'iron', bevel=.02); s.tube([(.58, .82, .90), (.82, .82, .90)], .014, 'steel', n=4)
            s.box((0, 1.52, .05), (1.8, .95, .05), 'timbd', bevel=.01)
            for x, y, r, m in ((-.55, 1.60, .24, 'brass'), (-.20, 1.40, .17, 'copper'), (.10, 1.66, .20, 'steel')):
                s.slab([(q_ * math.cos(a), q_ * math.sin(a)) for k in range(10) for q_, a in ((r * .82, TAU * (k - .25) / 10), (r, TAU * (k - .15) / 10), (r, TAU * (k + .15) / 10), (r * .82, TAU * (k + .25) / 10))], .05, m, c=(x, y, .10)); ball(s, (x, y, .13), r * .2, 'gold')
            [(s.tube([(x, 1.88, .10), (x, 1.45, .10)], .014, 'wood', n=4), s.box((x, 1.42, .10), (.07, .14, .03), 'steel', bevel=.005)) for x in (.45, .58, .71)]; s.tube(bend([(-.78, .76, .20), (-.80, 1.25, .22), (-.42, 1.32, .40)], 5), .022, 'brass', n=5); s.spike((-.38, 1.16, .44), (-.42, 1.36, .40), .13, 'brass', n=8, steps=1); ball(s, (-.38, 1.16, .44), .055, 'glow')
        _seat(s, i)


def gear(s, c, r, m, n=10, t=.05, rot=(0, 0, 0), hub='gold'):
    with s.at(c, rot):
        s.slab([(q_ * math.cos(a), q_ * math.sin(a)) for k in range(n) for q_, a in ((r * .82, TAU * (k - .25) / n), (r, TAU * (k - .15) / n), (r, TAU * (k + .15) / n), (r * .82, TAU * (k + .25) / n))], t, m); s.ringtube((0, 0, t * .5), r * .5, r * .08, m, n=8, k=4); ball(s, (0, 0, t * .5), r * .2, hub)


# ------------------------------------------------------------------ what the room's things are kept in
@prop(F, 128, n=8, ground=None)
def DormStore(s, i):
    """Shelves and cupboards against the left wall, 3.4 wide: 0 a bookcase and its ladder, 1 a hollow tree to hang clothes in, 2 half a boat stood on end among sea chests, 3 a moon-door cabinet with worlds on its shelves, 4 a smith's rack and a strongbox, 5 an ice cupboard with flowers frozen in it, 6 three coffins of curiosities, 7 lockers with portholes."""
    dmats(s)
    with s.at(*STORE):
        if i == 0:
            for q in (-1, 0, 1):
                s.box((q * 1.62 if q else 0, 1.60, .24), (.10, 3.2, .46), 'timby')
            s.box((0, 1.6, .03), (3.3, 3.2, .05), 'timbd'); s.box((0, 3.26, .26), (3.5, .16, .58), 'timb', bevel=.02); s.slab([(-1.7, 0), (1.7, 0), (.9, .16), (.3, .42), (0, .46), (-.3, .42), (-.9, .16)], .08, 'timb', c=(0, 3.32, .28)); star(s, (0, 3.54, .34), .12); s.box((0, .38, .26), (3.3, .76, .52), 'timbd', bevel=.01); [(s.box((x, .40, .53), (.74, .60, .03), 'timb', bevel=.01), ball(s, (x + .28 * (-1) ** k, .42, .56), .03, 'gold', 5, 3)) for k, x in enumerate((-1.22, -.42, .42, 1.22))]
            for j, y in enumerate((.80, 1.40, 2.00, 2.60)):
                s.box((0, y - .02, .25), (3.2, .05, .44), 'timb'); [shelf(s, a, b, y, .43, .30, .30, .44, 7 * j + k, .08) for k, (a, b) in enumerate(((-1.56, -.06), (.06, 1.56)))]
            [s.tube([(x, .02, .98), (x, 3.1, .50)], .035, 'timbt', n=5) for x in (.55, .98)]; [s.tube([(.55, y, .98 - (y - .02) * .156), (.98, y, .98 - (y - .02) * .156)], .028, 'timbt', n=5) for y in np.arange(.35, 3.0, .36)]
        elif i == 1:
            s.rings([[(a * (1.0 + .10 * math.sin(k * 2.2 + y * 1.4)) * w + dx, y, .36 + .42 * b * w) for k, (a, b) in enumerate((math.cos(t), math.sin(t)) for t in np.linspace(0, TAU, 13)[:-1])] for y, w, dx in ((0, 1.25, 0), (.25, .98, 0), (1.2, .82, .02), (2.2, .86, -.03), (2.7, 1.0, 0))], 'barky', crease=50, cap1='cut'); P = arch_pts(0, .95, .20, 2.0, 'round', 7); quadz(s, [(x, y, .80) for x, y in P], 'night', (0, 0, 1)); s.tube([(x, y, .80) for x, y in P + [P[0]]], .07, 'barkt', n=5)
            [cushion(s, (x, 1.35, .84), .20, .85, .10, m, (0, 0, a)) for x, m, a in ((-.26, 'wplum', 4), (0, 'cloth', -2), (.25, 'wamber', 3))]; s.tube([(-.42, 1.86, .84), (.42, 1.86, .84)], .02, 'cut', n=4); s.slab([(x - 0, y - .2) for x, y in P], .07, 'timby', c=(-.96, .2, 1.05), rot=(0, 118, 0)) if False else None
            for q in (-1, 1):
                for y, l in ((.75, .62), (1.55, .70), (2.3, .55)):
                    s.tube(bend([(q * .72, y - .16, .28), (q * 1.0, y - .10, .30), (q * (1.0 + l), y - .03, .28)], 4), [.09, .08, .065, .05, .04], 'barkt', n=6); s.box((q * 1.28, y, .28), (.70, .05, .34), 'cut', bevel=.01)
                    for k in range(3):
                        x = q * (1.05 + .22 * k); m = ('amber', 'coral', 'lime', 'sky', 'plum', 'pink')[(k + int(y * 3) + (q > 0)) % 6]; s.tube([(x, y + .03, .28), (x, y + .19, .28)], .075, m, n=7); s.tube([(x, y + .19, .28), (x, y + .24, .28)], .06, 'cut', n=7)
            [clump(s, (x, 2.75 + .1 * math.sin(k), .36), .42, n=6, b=3) for k, x in enumerate((-.9, -.45, 0, .45, .9))]; [ball(s, (x, y, .55), .05, 'glow', 5, 3) for x, y in ((-.6, 2.5), (.5, 2.55), (1.5, 1.75), (-1.55, .95))]; [(s.tube([(x, 0, .8), (x, h_, .8)], .04, 'white', n=5), s.blob((x, h_, .8), (.13, .07, .13), 'coral', n=7, k=3)) for x, h_ in ((1.25, .22), (1.45, .14), (-1.3, .18))]
        elif i == 2:
            Y = np.linspace(0, 3.2, 8); wd = [.70, .84, .90, .90, .82, .66, .42, .05]
            for k in range(7):
                for q in (-1, 1):
                    a, b = (q * wd[k], Y[k], .52), (q * wd[k + 1], Y[k + 1], .52); c, d = (q * wd[k + 1] * .55, Y[k + 1], .04), (q * wd[k] * .55, Y[k], .04); quadz(s, [a, b, c, d], 'timb', (q, 0, -.3)); quadz(s, [a, b, c, d], 'timbd', (-q, 0, .3))
                quadz(s, [(-wd[k] * .55, Y[k], .05), (wd[k] * .55, Y[k], .05), (wd[k + 1] * .55, Y[k + 1], .05), (-wd[k + 1] * .55, Y[k + 1], .05)], 'timbd', (0, 0, 1))
            [s.tube([(q * w_, y, .52) for w_, y in zip(wd, Y)], .05, 'gold', n=5) for q in (-1, 1)]
            for j, (y, w) in enumerate(((.62, .84), (1.25, .86), (1.85, .74), (2.35, .54))):
                s.box((0, y, .27), (w * 1.8, .05, .42), 'timb')
                for k, x in enumerate(np.linspace(-w * .6, w * .6, 4 if j < 3 else 2)):
                    m = (j * 3 + k) % 5
                    if m == 0: ball(s, (x, y + .13, .28), (.11, .09, .09), 'shell', 8, 4)
                    elif m == 1: vial(s, (x, y + .03, .28), 'glass', .06, .26)
                    elif m == 2: bk(s, (x, y + .03, .28), .20, .07, .26, 'b%d' % k, 14)
                    elif m == 3: s.slab(star5(.13, 5, .5), .04, 'coral', c=(x, y + .14, .28), rot=(-12, 0, 8))
                    else: ball(s, (x, y + .13, .28), .10, 'glow', 8, 5)
            for x, y, w, h_, m, a in ((-1.32, 0, .82, .56, 'timb', 6), (-1.30, .56, .66, .42, 'wood', -8), (1.34, 0, .86, .60, 'timb', -5)):
                with s.at((x, y, .42), (0, a, 0)):
                    s.box((0, h_ * .36, 0), (w, h_ * .72, .56), m, bevel=.02); s.tube([(-w / 2, h_ * .72, 0), (w / 2, h_ * .72, 0)], .28, m, n=10, flat=(1, .62)); [s.box((e * w * .34, h_ * .42, 0), (.05, h_ * .86, .60), 'gold', bevel=.01) for e in (-1, 1)]; s.box((0, h_ * .62, .30), (.12, .14, .04), 'gold', bevel=.01)
            wheel(s, (1.30, 1.42, .10), .52, axis='z', spokes=8, rim='timb', tyre='timbd', hub='gold', w=.07) if False else (s.ringtube((1.30, 1.42, .10), .42, .05, 'timb', n=14, k=5), [s.tube([(1.30 + .06 * math.cos(a), 1.42 + .06 * math.sin(a), .10), (1.30 + .60 * math.cos(a), 1.42 + .60 * math.sin(a), .10)], .028, 'timbt', n=4) for a in np.linspace(0, TAU, 9)[:-1]], ball(s, (1.30, 1.42, .12), .09, 'gold')); s.tube([(-1.62, .0, .72), (-1.2, 2.5, .08)], .03, 'timbt', n=5); s.slab([(0, 0), (.13, .1), (.12, .6), (0, .72), (-.12, .6), (-.13, .1)], .03, 'timb', c=(-1.21, 2.3, .10), rot=(0, 0, -9))
            [s.blob((x, y, .16), (.13, .13, .13), m, n=8, k=5) for x, y, m in ((-1.52, 1.62, 'red'), (-1.40, 1.36, 'white'), (-1.62, 1.18, 'sky'))]
        elif i == 3:
            P = arch_pts(0, 1.5, .10, 2.9, 'round', 9); s.rings([[(x * a, y, z) for x, y in P] for z, a in ((.04, 1.06), (.52, 1.06))], 'timb', crease=25, cap1='navy'); s.tube([(x, y, .53) for x, y in P], .06, 'gold', n=5); s.slab(crescent(.44), .06, 'gold', c=(-.05, 1.95, .55), rot=(0, 0, 20)); [star(s, (x, y, .55), r, 'glow', .03, (0, 0, a)) for x, y, r, a in ((.32, 2.3, .11, 0), (.42, 1.75, .07, 20), (-.45, 1.2, .09, 40), (.15, 1.0, .13, 10), (-.2, .6, .07, 0), (.42, .55, .08, 30))]; s.tube([(0, .14, .54), (0, 2.9, .54)], .018, 'gold', n=3); [ball(s, (q * .10, 1.35, .57), .04, 'gold') for q in (-1, 1)]
            for q in (-1, 1):
                for j, y in enumerate((.30, 1.05, 1.80, 2.45)):
                    A = np.linspace(-math.pi / 2, math.pi / 2, 7); s.rings([[(q * (1.02 + .66 * math.cos(a)), yy, .03 + .24 * (1 + math.sin(a))) for a in A] + [(q * 1.02, yy, .5), (q * 1.02, yy, .03)] for yy in (y, y + .05)], 'timb', crease=30); m = (j * 2 + (q > 0)) % 5; x = q * 1.32
                    if m == 0:
                        ball(s, (x, y + .26, .26), .19, 'coral', 10, 6); s.ringtube((x, y + .26, .26), .28, .02, 'gold', n=14, k=4, rot=(70, 0, 20))
                    elif m == 1: [s.box((x - .20 + .10 * k, y + .20, .26), (.08, .30 + .04 * (k % 2), .24), 'b%d' % ((k + j) % 7)) for k in range(5)]
                    elif m == 2: ball(s, (x, y + .24, .26), .17, 'sky', 10, 6); s.lathe([(0, 0)], 'gold') if False else None
                    elif m == 3: ball(s, (x, y + .23, .26), .16, 'glow', 10, 6)
                    else: ball(s, (x, y + .22, .26), .15, 'lime', 10, 6); ball(s, (x + .24, y + .30, .30), .05, 'cream')
                s.tube([(q * 1.66, .02, .27), (q * 1.66, 2.5, .27)], .035, 'gold', n=5)
        elif i == 4:
            [s.box((q * 1.62, 1.3, .12), (.12, 2.6, .20), 'timby') for q in (-1, 1)]; [s.box((0, y, .10), (3.3, .14, .12), 'timb') for y in (1.55, 2.45)]
            for k, x in enumerate((-1.35, -1.0, -.62, -.2, .25, .62, 1.0, 1.34)):
                y = 2.38; m = ('iron', 'steel', 'copper', 'gold')[k % 4]; s.tube([(x, y, .20), (x, y - .10, .24)], .015, 'iron', n=3)
                if k % 4 == 0: s.tube([(x, y - .08, .24), (x, y - .85, .24)], .022, 'wood', n=5); s.box((x, y - .85, .24), (.24, .14, .11), m, bevel=.01)
                elif k % 4 == 1: [s.tube(bend([(x + q * .02, y - .08, .24), (x + q * .06, y - .45, .24), (x + q * .01, y - .55, .24), (x + q * .08, y - .80, .24)], 5), .016, m, n=4) for q in (-1, 1)]
                elif k % 4 == 2: s.slab([(0, 0), (.13, -.10), (.13, -.36), (0, -.56), (-.13, -.36), (-.13, -.10)], .04, m, c=(x, y - .08, .24)); star(s, (x, y - .34, .27), .09)
                else: s.tube([(x, y - .08, .24), (x, y - .30, .24)], .022, 'leather', n=5); s.slab([(-.05, 0), (.05, 0), (.045, -.5), (0, -.60), (-.045, -.5)], .02, 'steel', c=(x, y - .30, .24)); s.box((x, y - .30, .24), (.22, .04, .05), 'gold')
            s.box((-.72, .42, .36), (1.55, .72, .62), 'timbd', bevel=.02); s.tube([(-1.49, .78, .36), (.05, .78, .36)], .31, 'timb', n=10, flat=(1, .5)); [s.box((x, .46, .36), (.10, .92, .68), 'iron', bevel=.01) for x in (-1.30, -.72, -.14)]; s.box((-.72, .70, .70), (.26, .26, .06), 'gold', bevel=.02); s.box((-.72, .67, .74), (.05, .09, .02), 'ink')
            s.box((.95, .55, .34), (1.1, .06, .60), 'iron'); s.box((.95, 1.10, .28), (1.1, .06, .48), 'iron'); [s.tube([(x, 0, z), (x, 1.12, .28 if z < .3 else .44)], .03, 'iron', n=4) for x in (.45, 1.45) for z in (.12, .56)]
            r = np.random.default_rng(4); [s.gem((.55 + .16 * k, 1.13 + .06, .26 + .06 * (k % 2)), .07 + .03 * r.random(), .22 + .12 * r.random(), ('glow', 'coral', 'amber')[k % 3], n=5, rot=(r.uniform(-20, 20), 0, r.uniform(-20, 20))) for k in range(6)]; [s.box((.60 + .22 * (k % 4), .62 + .10 * (k // 4), .34), (.20, .09, .34), ('gold', 'copper', 'steel')[k % 3], bevel=.015) for k in range(7)]; [s.blob((.55 + .2 * k, .10, .4), (.13, .10, .12), 'coal', n=6, k=3) for k in range(5)]
        elif i == 5:
            for q in (-1, 1):
                s.rings([[(q * .84 + a * .72, y, .28 + b * .25) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (.10, 2.30)], 'iced', crease=20, cap1='ice'); [s.box((q * .84 + e * .74, 1.2, .54), (.08, 2.3, .08), 'ice', bevel=.01) for e in (-1, 1)]; [s.box((q * .84, y, .54), (1.5, .08, .08), 'ice', bevel=.01) for y in (.10, 1.2, 2.30)]
                for y, k0 in ((.42, 0), (1.52, 3)):        # what's frozen in it
                    for k in range(3):
                        x = q * .84 - .42 + .42 * k; flower(s, (x, y - .16, .545), .42, .11, (k + k0) % 3)
                ball(s, (q * .22, 1.32, .60), .05, 'gold')
            [s.gem((x, 2.34, .30), .11 + .05 * (k % 3), .6 + .45 * (k % 2), 'ice', n=6, rot=(0, 0, 5 * (-1) ** k)) for k, x in enumerate(np.linspace(-1.5, 1.5, 9))]; s.blob((0, 2.34, .30), (1.6, .13, .30), 'snow', n=12, k=3); [s.spike((x, .12, .55), (x, .12 - .001, .55), .01, 'ice', n=3, steps=1) if False else None for x in (0,)]
            [s.tube(bend([(1.72, .02, z), (1.74, 1.3, z), (1.72, 2.05, z - .02), (1.66, 2.25, z + .14)], 6), .05, m, n=5, flat=(1, .35)) for z, m in ((.18, 'red'), (.38, 'red'))]; [s.box((-1.70, .16 + .20 * k, .34), (.20, .18, .46), ('timb', 'timbd')[k % 2], bevel=.02) for k in range(3)]
            for q in (0, 1):
                with s.at((-1.72, .78, .20 + .26 * q), (0, 80, 0)):
                    s.tube([(0, 0, 0), (0, .20, 0)], .055, 'white', n=6); s.blob((0, .02, .07), (.055, .05, .11), 'white', n=6, k=4); s.box((0, -.06, .05), (.02, .04, .30), 'steel')
        elif i == 6:
            C_ = [(-.30, 0), (-.46, 1.75), (-.24, 2.45), (.24, 2.45), (.46, 1.75), (.30, 0)]
            for j, (x, h_) in enumerate(((-1.12, .92), (0, 1.12), (1.12, .92))):
                with s.at((x, .06, .02), (0, 0, 0), (1, h_, 1)):
                    s.rings([[(a * 1.10, b * 1.03 - .03, z) for a, b in C_] for z in (.0, .46)], 'timbd', crease=20, cap1='timb'); quadz(s, [(a, b + .03, .465) for a, b in C_], 'velvet', (0, 0, 1)); s.tube([(a * 1.05, b * 1.01, .47) for a, b in C_ + [C_[0]]], .05, 'gold' if j == 1 else 'timbt', n=4)
                    for k, y in enumerate((.50, 1.05, 1.60, 2.05)):
                        w = np.interp(y, (0, 1.75, 2.45), (.30, .46, .24)); s.box((0, y, .52), (w * 1.9, .05, .24), 'timb', bevel=.01); m = (j * 2 + k) % 6
                        if m == 0:
                            s.blob((0, y + .17, .54), (.12, .13, .12), 'bone', n=8, k=5); [ball(s, (q * .045, y + .17, .645), .028, 'ink', 5, 3) for q in (-1, 1)]; s.box((0, y + .06, .60), (.12, .06, .08), 'bone', bevel=.01)
                        elif m == 1: [vial(s, (-.18 + .18 * q, y + .03, .54), ('lime', 'plum', 'coral')[q], .055, .26) for q in range(3)]
                        elif m == 2: [candle(s, (-.16 + .16 * q, y + .02, .54), .16 + .08 * (q == 1), .032) for q in range(3)]
                        elif m == 3: bk(s, (0, y + .03, .54), .30, .08, .22, 'b1', 4); bk(s, (.02, y + .11, .54), .26, .07, .20, 'b4', -8); ball(s, (0, y + .25, .54), .08, 'glow', 8, 5)
                        elif m == 4: s.tube(bend([(-.14, y + .03, .54), (-.16, y + .26, .54), (0, y + .34, .54), (.05, y + .2, .56)], 5), [.05, .045, .04, .03, .025, .01], 'char', n=6); ball(s, (.16, y + .10, .54), .07, 'red', 7, 4)
                        else: s.tube([(0, y + .03, .54), (0, y + .12, .54)], [.08, .03], 'gold', n=7); s.gem((0, y + .24, .54), .09, .26, 'glow', n=6)
            [s.spike((x, 2.36 + .30 * (x == 0), .25), (x, 2.75 + .40 * (x == 0), .25), .06, 'gold', n=4, steps=1) for x in (-1.12, 0, 1.12)]
        else:
            for j, x in enumerate((-1.26, -.42, .42, 1.26)):
                s.box((x, 1.25, .26), (.80, 2.4, .48), ('copper', 'timb', 'brass', 'timb')[j], bevel=.03); s.box((x, 1.25, .51), (.68, 2.2, .03), ('timbd', 'copper', 'timbd', 'brass')[j], bevel=.01); s.ringtube((x, 1.85, .54), .19, .04, 'gold', n=12, k=4); quadz(s, [(x + .18 * math.cos(a), 1.85 + .18 * math.sin(a), .535) for a in np.linspace(0, TAU, 13)[:-1]], 'glow' if j % 2 else 'sky', (0, 0, 1)); [s.box((x, .62 + .10 * k, .535), (.40, .03, .02), 'ink') for k in range(4)]; s.ringtube((x + .24, 1.25, .56), .055, .014, 'steel', n=8, k=4); [ball(s, (x + a * .30, 1.25 + b * 1.04, .53), .025, 'gold', 4, 3) for a in (-1, 1) for b in (-1, 1)]
            s.box((0, 2.50, .28), (3.5, .12, .56), 'iron', bevel=.02); s.box((0, .04, .28), (3.4, .08, .52), 'iron'); [gear(s, (x, y, .28), r, m, n) for x, y, r, m, n in ((-1.1, 2.86, .34, 'brass', 12), (-.62, 2.74, .22, 'copper', 9), (.9, 2.80, .28, 'steel', 10))]; s.tube(bend([(1.55, 2.5, .28), (1.55, 3.2, .28), (.6, 3.3, .20), (.2, 3.3, .10), (.2, 4.2, .10)], 8), .055, 'copper', n=6); [s.belt((x, y, z), .075, .075, .06, .02, 'brass', n=8) for x, y, z in ((1.55, 2.75, .28), (.2, 3.7, .10))]
            with s.at((.12, 2.80, .30)):
                s.ringtube((0, 0, .02), .22, .035, 'brass', n=14, k=4); quadz(s, [(.21 * math.cos(a), .21 * math.sin(a), .02) for a in np.linspace(0, TAU, 15)[:-1]], 'white', (0, 0, 1)); [s.box((.16 * math.cos(a), .16 * math.sin(a), .03), (.05, .012, .01), 'ink', rot=(0, 0, math.degrees(a))) for a in np.linspace(-.6, 3.7, 8)]; s.box((.05, .05, .035), (.02, .18, .01), 'red', rot=(0, 0, -45))


# ------------------------------------------------------------------ the hearth: every one of them round the same fire
@prop(F, 64, ground=None)
def DormFire(s):
    """The fire itself, for any hearth: tongues over logs. Slot Glow (its colour)."""
    dmats(s); s.paint('hot', 'glow', C(1, .97, .84), hot=C(1, 1, .95)); (hx, hy, hz), ht = HEARTH
    with s.at((hx, hy, hz), ht):
        [s.tube([(-.32, .30 + .05 * k, .36 + .12 * k), (.32, .32 + .05 * (1 - k), .52 - .10 * k)], .055, 'darkt', n=6, cap0='ember', cap1='ember') for k in (0, 1)]; [s.tube(bend([(x, .32, z), (x + .04 * q, .32 + h_ * .45, z), (x - .02 * q, .32 + h_, z)], 5), [w, w * 1.15, w * .9, w * .55, w * .25, .003], 'glow', n=6) for x, z, h_, w, q in ((-.20, .44, .46, .085, 1), (0, .42, .72, .12, -1), (.21, .46, .50, .09, 1), (.10, .54, .36, .06, -1))]; s.tube(bend([(0, .32, .50), (.02, .5, .50), (0, .70, .50)], 4), [.07, .075, .05, .025, .003], 'hot', n=5)


@prop(F, 128, n=8, ground=None)
def DormHearth(s, i):
    """A fireplace against the right wall, 2.6 wide, its fire .45 out from the wall and .3 up: 0 stone with a clock on the mantel, 1 a clay oven grown over, 2 a ship's stove, 3 a crescent holding a star, 4 a dragon's open mouth, 5 a hearth of ice, 6 a black pointed arch with gargoyles, 7 a boiler. Slots Timber, Glow."""
    dmats(s); s.paint('soot', 'stone', C(.12, .10, .12), crack=6); s.paint('warm', 'stone', C(.78, .70, .64), crack=4); s.paint('clay', 'plain', C(.80, .52, .36), brush=.5); s.paint('blackm', 'stone', C(.20, .17, .23), crack=3); s.paint('scale', 'plain', C(.62, .18, .12), brush=.7)

    def mouth(w=1.1, h=1.05, kind='round', z0=.10, z1=.70, y0=.10):
        """The inside of it: a dark box open to the front."""
        x = w / 2; quadz(s, [(-x, y0, z0), (x, y0, z0), (x, y0 + h, z0), (-x, y0 + h, z0)], 'soot', (0, 0, 1)); quadz(s, [(-x, y0, z0), (x, y0, z0), (x, y0, z1), (-x, y0, z1)], 'soot', (0, 1, 0)); [quadz(s, [(q * x, y0, z0), (q * x, y0 + h, z0), (q * x, y0 + h, z1), (q * x, y0, z1)], 'soot', (-q, 0, 0)) for q in (-1, 1)]; quadz(s, [(-x, y0 + h, z0), (x, y0 + h, z0), (x, y0 + h, z1), (-x, y0 + h, z1)], 'soot', (0, -1, 0))
    def grate(z=.45):
        [s.tube([(x, .24, z - .22), (x, .24, z + .22), (x, .36, z + .26)], .018, 'iron', n=4) for x in np.linspace(-.36, .36, 5)]; [s.tube([(-.42, .22, z + q * .16), (.42, .22, z + q * .16)], .022, 'iron', n=4) for q in (-1, 1)]; [s.tube([(q * .38, .22, z + e * .16), (q * .38, .10, z + e * .16)], .02, 'iron', n=4) for q in (-1, 1) for e in (-1, 1)]
    with s.at(*HEARTH):
        if i == 0:
            mouth(); grate(); [s.box((q * .86, .66, .36), (.62, 1.32, .72), 'warm', bevel=.03) for q in (-1, 1)]; [s.box((q * .60 + .0, .18 + .30 * k, .40), (.18 if k % 2 else .28, .28, .74), 'stone', bevel=.02) for q in (-1, 1) for k in range(4)]; s.box((0, 1.30, .36), (2.34, .30, .72), 'warm', bevel=.02); s.slab([(-.16, 0), (.16, 0), (.24, .34), (-.24, .34)], .10, 'stone', c=(0, 1.12, .74)); s.box((0, 1.54, .40), (2.6, .14, .86), 'timb', bevel=.02); s.rings([[(a * w, y, b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((1.6, 1.0, .60), (3.2, .72, .46), (TOP, .72, .46))], 'warm', crease=20); s.box((0, .05, .60), (2.4, .10, 1.2), 'stone', bevel=.02)
            with s.at((0, 1.61, .50)):
                s.rings([s.ring((0, y, 0), a, b, 8, phase=.5) for y, a, b in ((0, .22, .11), (.06, .20, .10), (.30, .17, .09), (.40, .08, .06))], 'timb', crease=30); quadz(s, [(.10 * math.cos(a), .20 + .10 * math.sin(a), .105) for a in np.linspace(0, TAU, 13)[:-1]], 'white', (0, 0, 1)); s.ringtube((0, .20, .105), .10, .014, 'gold', n=12, k=4); s.box((0, .235, .112), (.012, .07, .006), 'ink'); s.box((.025, .20, .112), (.05, .012, .006), 'ink')
            [candle(s, (q * .85, 1.61, .50), .24, .035, 'brass') for q in (-1, 1)]; [s.box((.42 + .08 * k, 1.73, .46), (.06, .22 + .03 * (k % 2), .18), 'b%d' % k) for k in range(4)]; ball(s, (-.45, 1.70, .50), .09, 'glow', 8, 5); [s.tube([(1.10, .1, .84), (1.14, .95, .74)], .014, 'iron', n=4), s.tube([(1.20, .1, .84), (1.18, .90, .74)], .014, 'iron', n=4)]
        elif i == 1:
            mouth(1.0, .92); grate(); P = arch_pts(0, 1.0, .10, 1.0, 'round', 7); R = [(1.35, 0), (1.36, .5), (1.20, 1.1), (.86, 1.65), (.42, 1.95)]
            for (x0, y0), (x1, y1) in zip(R, R[1:] + [(.0, 2.02)]):
                n = 5
                for k in range(n):
                    a0, a1 = math.pi * k / n, math.pi * (k + 1) / n; f = lambda x, a, y: (x * math.cos(a), y, .04 + .80 * x / 1.36 * math.sin(a)); c = (a0 + a1) / 2
                    if k == 2 and y1 < 1.2:
                        continue
                    quadz(s, [f(x0, a0, y0), f(x0, a1, y0), f(x1, a1, y1), f(x1, a0, y1)], 'clay', (math.cos(c), .4, math.sin(c)))
            quadz(s, [(-.50, .10, .72), (-.50, 1.12, .72), (-.46, 1.12, .62), (-.46, .1, .8)], 'clay', (0, 0, 1)) if False else None; s.tube([(x, y, .78 - .06 * max(0, y - .5)) for x, y in P], .13, 'stone', n=5); s.box((0, .05, .62), (2.3, .10, 1.15), 'stone', bevel=.03); s.tube(bend([(-.1, 1.8, .34), (-.15, 2.8, .30), (.12, 3.6, .26), (0, TOP, .26)], 6), [.34, .30, .26, .25, .24, .24, .26], 'clay', n=8); [clump(s, p, r_, n=6, b=3) for p, r_ in (((-.9, 1.55, .5), .34), ((.8, 1.6, .5), .36), ((-1.2, .6, .7), .26), ((.2, 2.1, .4), .32), ((1.2, .3, .8), .26))]; [(s.tube([p, np.array(p) + [0, .14, .02]], .03, 'white', n=5), s.blob(np.array(p) + [0, .15, .02], (.10, .06, .10), m, n=7, k=3)) for p, m in (((.55, 1.9, .55), 'coral'), ((.72, 1.80, .60), 'amber'), ((-1.05, 1.32, .62), 'coral'), ((1.1, .1, 1.0), 'coral'), ((1.24, .1, .9), 'amber'))]; [s.tube([(-.95 + .09 * k, .16, .72 + .04 * (k % 2)), (-.95 + .09 * k, .18, 1.12)], .05, 'barkt', n=6, cap1='cut') for k in range(3)]
            for a, b in (((-.62, .72), (-.46, .10)), ((.62, .72), (.46, .10))): quadz(s, [(a[0], .10, .74), (a[0], 1.1, .70), (b[0], 1.1, .66), (b[0], .10, .70)], 'clay', (0, 0, 1))
        elif i == 2:
            mouth(.80, .78, z0=.18, z1=.72, y0=.22); grate(); s.rings([s.ring((0, y, .46), a, a * .92, 12) for y, a in ((.16, .42), (.22, .56), (.60, .66), (1.05, .60), (1.24, .44), (1.32, .46), (1.36, .40))], 'iron', crease=40) if False else None
            for k in range(12):          # a round belly with a gap for its door
                a0, a1 = TAU * k / 12, TAU * (k + 1) / 12; c = (a0 + a1) / 2
                for (y0, r0), (y1, r1) in zip(((.14, .44), (.24, .58), (.62, .68)), ((.24, .58), (.62, .68), (1.02, .62))):
                    if math.sin(c) > .75 and y0 >= .24:
                        continue
                    f = lambda a, r, y: (r * math.cos(a), y, .46 + r * .84 * math.sin(a)); quadz(s, [f(a0, r0, y0), f(a1, r0, y0), f(a1, r1, y1), f(a0, r1, y1)], 'iron', (math.cos(c), 0, math.sin(c)))
            s.rings([s.ring((0, y, .46), a, a * .84, 12) for y, a in ((1.0, .62), (1.22, .46), (1.30, .50), (1.36, .44))], 'iron', crease=30); [s.belt((0, y, .46), r, r * .84, .06, .03, 'brass', n=12) for y, r in ((1.02, .64), (.22, .60))]; [paw(s, (q * .42, 0, .46 + e * .32), .11, 'brass') for q in (-1, 1) for e in (-1, 1)]; [s.tube([(q * .42, .05, .46 + e * .32), (q * .40, .20, .46 + e * .28)], .06, 'iron', n=5) for q in (-1, 1) for e in (-1, 1)]; s.tube([(0, 1.3, .40), (0, 2.8, .40), (0, 3.4, .24), (0, TOP, .24)], .15, 'iron', n=8); [s.belt((0, y, .40 if y < 3 else .24), .165, .165, .07, .02, 'brass', n=8) for y in (1.9, 2.8, 4.2)]
            with s.at((.70, .24, 1.0), (0, -62, 0)):
                s.box((0, .38, 0), (.62, .74, .05), 'iron', bevel=.02); [s.box((0, .22 + .14 * k, .03), (.42, .05, .03), 'glow') for k in range(3)]
            s.box((0, 1.60, .22), (2.5, .10, .44), 'timb', bevel=.03); [s.tube(bend([(q * 1.05, 1.02, .05), (q * 1.05, 1.42, .08), (q * 1.05, 1.55, .32)], 3), .05, 'timbt', n=5) for q in (-1, 1)]; s.lathe([(0, 0)], 'copper') if False else None
            with s.at((.85, 1.65, .24)):
                s.lathe([(.12, 0), (.16, .08), (.13, .18), (.05, .22)], 'copper', n=9); s.tube(bend([(.13, .08, 0), (.24, .12, 0), (.27, .22, 0)], 3), .025, 'copper', n=5); s.ringtube((0, .24, 0), .11, .012, 'brass', n=10, k=3, arc=180)
            [s.tube([(-.95 + .16 * k, 1.65, .22), (-.95 + .16 * k, 1.90 - .04 * k, .22)], [.06, .05], ('white', 'sky', 'coral')[k], n=7) for k in range(3)]; s.tube([(-1.1, 2.55, .14), (1.1, 2.55, .14)], .015, 'rope', n=3); [(s.blob((x, 2.28, .14), (.06, .16, .03), 'steel', n=7, k=4), s.slab([(0, 0), (.08, -.10), (-.08, -.10)], .015, 'steel', c=(x, 2.14, .14))) for x in (-.8, -.45, .5, .85)]; s.box((0, .05, .60), (2.0, .10, 1.2), 'stone', bevel=.02)
        elif i == 3:
            s.rings([s.ring((0, y, .62), a, a * .72, 14) for y, a in ((0, 1.2), (.08, 1.2), (.10, 1.1))], 'navy', crease=20); s.slab([(1.25 * x, 1.25 * y) for x, y in crescent(1.0, .30, 15)], .22, 'gold', c=(0, 1.30, .34), rot=(0, 0, 90)); s.rings([s.ring((0, y, .46), a, a, 10) for y, a in ((.06, .32), (.14, .10), (.18, .10))], 'gold', crease=30) if False else None; s.lathe([(0, 0)], 'gold') if False else s.rings([s.ring((0, y, .46), a, a * .8, 12) for y, a in ((.10, .20), (.16, .44), (.28, .56), (.30, .50), (.20, .36))], 'steel', crease=30, cap1='ember'); [star(s, (x, y, z), r, 'glow', .05, (0, 0, a)) for x, y, z, r, a in ((0, 1.75, .46, .26, 0), (-.55, 1.95, .36, .12, 20), (.52, 2.05, .36, .15, 40), (-.32, 2.35, .30, .09, 10), (.24, 2.5, .3, .11, 0))]; [s.tube([(x, y + .1, z), (x * .8, TOP, z - .06)], .007, 'gold', n=3) for x, y, z in ((0, 1.95, .46), (-.55, 2.03, .36), (.52, 2.15, .36), (-.32, 2.42, .3), (.24, 2.58, .3))]
            s.box((0, 3.05, .10), (2.4, .06, .20), 'timb', bevel=.01) if False else None; [(s.tube([(q * 1.12, 0, .30), (q * 1.12, 1.25, .30)], .05, 'timbt', n=6), ball(s, (q * 1.12, 1.42, .30), .17, m, 10, 6), s.ringtube((q * 1.12, 1.42, .30), .24, .016, 'gold', n=12, k=4, rot=(72, 0, 14 * q))) for q, m in ((-1, 'coral'), (1, 'sky'))]
        elif i == 4:
            mouth(1.1, .95); grate(); s.blob((0, 1.55, .30), (1.18, .62, .72), 'scale', n=12, k=6); [s.box((q * .98, .60, .34), (.66, 1.24, .64), 'scale', bevel=.10) for q in (-1, 1)]; s.blob((0, 1.28, .92), (.62, .24, .40), 'scale', n=10, k=5); [s.blob((q * .24, 1.38, 1.24), (.12, .09, .09), 'scale', n=7, k=4) for q in (-1, 1)]; [ball(s, (q * .24, 1.38, 1.32), .045, 'ink', 5, 3) for q in (-1, 1)]; [(s.blob((q * .62, 1.78, .74), (.20, .17, .14), 'gold', n=8, k=4), s.blob((q * .64, 1.78, .85), (.05, .15, .05), 'ink', n=5, k=4), s.blob((q * .62, 1.96, .72), (.28, .09, .20), 'scale', n=7, k=3, rot=(0, 0, q * -18))) for q in (-1, 1)]; [s.spike((q * .66, 1.95, .30), (q * 1.15, 2.95, .10), .16, 'bone', n=6, steps=3) for q in (-1, 1)]; [s.spike((q * 1.05, 1.5, .4), (q * 1.45, 1.85, .2), .10, 'gold', n=5, steps=1) for q in (-1, 1)]
            [s.spike((x, 1.16, .84 - .25 * abs(x)), (x, .90, .86 - .25 * abs(x)), .06, 'bone', n=5, steps=1) for x in np.linspace(-.48, .48, 6)]; [s.spike((x, .14, .86 - .25 * abs(x)), (x, .34, .86 - .25 * abs(x)), .05, 'bone', n=5, steps=1) for x in np.linspace(-.48, .48, 6)]; s.box((0, .07, .55), (1.9, .14, .95), 'scale', bevel=.04); [s.spike((0, 2.1 + .32 * k, .22 - .04 * k), (0, 2.45 + .32 * k, .10), .14 - .02 * k, 'gold', n=4, steps=1) for k in range(3)]; s.rings([[(a * w, y, b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((1.9, .55, .40), (TOP, .48, .34))], 'soot', crease=20)
        elif i == 5:
            mouth(1.1, 1.0); [s.gem((q * .82, .72, .38), .30, 1.7, ('iced', 'ice')[(q > 0)], n=6, rot=(0, 0, q * -3)) for q in (-1, 1)]; [s.gem((q * 1.14, .50, .30), .20, 1.15, 'ice', n=6, rot=(0, 0, q * -9)) for q in (-1, 1)]; s.box((0, 1.34, .38), (2.3, .34, .76), 'iced', bevel=.05); s.box((0, 1.54, .40), (2.6, .10, .86), 'ice', bevel=.03); s.blob((0, 1.60, .42), (1.25, .09, .40), 'snow', n=12, k=3); [s.spike((x, 1.20, .74), (x, 1.20 - h_, .74), .045, 'ice', n=5, steps=1) for x, h_ in zip(np.linspace(-.95, .95, 12), (.34, .2, .42, .26, .16, .30, .22, .36, .18, .4, .24, .3))]; s.rings([[(a * w, y, b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((1.6, .85, .54), (2.8, .55, .40), (TOP, .50, .36))], 'ice', crease=20); s.box((0, .05, .60), (2.4, .10, 1.2), 'iced', bevel=.03); [s.box((0, 2.35, .50), (.06, .75, .05), 'snow', rot=(-12, 0, a)) for a in (0, 60, 120)]; ball(s, (0, 2.35, .53), .08, 'glow'); [s.gem((x, 1.66, .5), .06, h_, 'glow', n=5) for x, h_ in ((-.9, .34), (-.75, .22), (.85, .3))]
            with s.at((.45, 1.64, .48)):          # a snowman on the mantel
                ball(s, (0, .09, 0), .10, 'white', 8, 5); ball(s, (0, .23, 0), .07, 'white', 8, 5); s.spike((0, .23, .06), (0, .22, .14), .015, 'amber', n=4, steps=1); s.belt((0, .16, 0), .065, .065, .03, .015, 'red', n=8)
        elif i == 6:
            mouth(1.1, 1.0); grate(); P = arch_pts(0, 1.24, .08, 1.45, 'point', 9); s.tube([(x, y, .74) for x, y in P], .15, 'blackm', n=5); s.tube([(x * 1.22, y * 1.08, .68) for x, y in P], .10, 'blackm', n=5)
            for k in range(1, len(P) - 2):
                (x0, y0), (x1, y1) = P[k], P[k + 1]
                if max(y0, y1) > 1.05: quadz(s, [(x0, max(1.05, 1.05), .70), (x1, 1.05, .70), (x1, max(y1, 1.06), .70), (x0, max(y0, 1.06), .70)], 'soot', (0, 0, 1))
            [s.box((q * .95, .80, .34), (.58, 1.6, .68), 'blackm', bevel=.03) for q in (-1, 1)]; [s.spike((q * .95, 1.6, .34), (q * .95, 2.75, .34), .20, 'blackm', n=4, steps=1) for q in (-1, 1)]; s.box((0, 1.86, .34), (1.4, .52, .60), 'blackm', bevel=.03); s.box((0, 2.14, .40), (2.0, .10, .76), 'timb', bevel=.02); s.rings([[(a * w, y, b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((2.2, .72, .5), (3.6, .46, .36), (TOP, .46, .36))], 'blackm', crease=20); s.box((0, .05, .60), (2.4, .10, 1.2), 'blackm', bevel=.02)
            for q in (-1, 1):
                with s.at((q * .95, 1.66, .62), (0, q * 14, 0)):
                    s.blob((0, .10, 0), (.13, .16, .13), 'blackm', n=8, k=5); s.blob((0, .30, .06), (.10, .09, .11), 'blackm', n=7, k=4); [s.spike((e * .06, .36, .02), (e * .12, .50, -.03), .035, 'blackm', n=4, steps=1) for e in (-1, 1)]; [ball(s, (e * .04, .32, .15), .018, 'glow', 4, 3) for e in (-1, 1)]; [s.slab([(0, 0), (e * .30, .24), (e * .34, .04), (e * .22, -.02), (e * .18, -.14), (e * .06, -.10)], .03, 'blackm', c=(e * .06, .16, -.08), rot=(0, e * -18, 0)) for e in (-1, 1)]
            [candle(s, (-.7 + .20 * k, 2.19, .5), .18 + .10 * (k % 3), .034) for k in (0, 1, 2, 5, 6, 7)]; s.blob((0, 2.30, .48), (.10, .11, .12), 'bone', n=8, k=5); [ball(s, (q * .04, 2.30, .59), .024, 'ink', 5, 3) for q in (-1, 1)]
        else:
            mouth(.86, .80, z0=.16, z1=.74, y0=.20); grate()
            for k in range(14):
                a0, a1 = TAU * k / 14, TAU * (k + 1) / 14; c = (a0 + a1) / 2
                if not (math.sin(c) > .78):
                    f = lambda a, y: (.80 * math.cos(a), y, .52 + .60 * math.sin(a)); quadz(s, [f(a0, .12), f(a1, .12), f(a1, 1.05), f(a0, 1.05)], 'copper', (math.cos(c), 0, math.sin(c)))
            s.rings([s.ring((0, y, .52), a, a * .75, 14) for y, a in ((1.04, .80), (1.9, .80), (2.15, .60), (2.3, .30))], 'copper', crease=40); [s.belt((0, y, .52), .82, .62, .09, .03, 'brass', n=14) for y in (.16, 1.06, 1.86)]; [ball(s, (.84 * math.cos(a), y, .52 + .64 * math.sin(a)), .035, 'gold', 5, 3) for y in (1.06, 1.86) for a in np.linspace(.2, math.pi - .2, 7)]; s.ringtube((0, 1.46, 1.12), .20, .045, 'brass', n=14, k=5); quadz(s, [(.19 * math.cos(a), 1.46 + .19 * math.sin(a), 1.12) for a in np.linspace(0, TAU, 15)[:-1]], 'white', (0, 0, 1)); s.box((.05, 1.51, 1.14), (.02, .16, .01), 'red', rot=(0, 0, -45)); s.tube([(0, 2.25, .52), (0, 3.3, .52), (0, 3.7, .24), (0, TOP, .24)], .17, 'copper', n=8); [s.belt((0, y, z), .19, .19, .08, .025, 'brass', n=8) for y, z in ((2.5, .52), (3.2, .52), (4.3, .24))]
            for q in (-1, 1):
                s.tube(bend([(q * .78, 1.6, .4), (q * 1.12, 1.6, .36), (q * 1.15, .9, .30), (q * 1.15, 0, .30)], 6), .06, 'brass', n=6); s.ringtube((q * 1.15, 1.02, .42), .13, .025, 'red', n=10, k=4); [s.tube([(q * 1.15 - .12 * math.cos(a), 1.02 - .12 * math.sin(a), .42), (q * 1.15 + .12 * math.cos(a), 1.02 + .12 * math.sin(a), .42)], .012, 'red', n=3) for a in (0, 1.05, 2.1)]
            [gear(s, (x, y, .14), r, m, n) for x, y, r, m, n in ((-1.0, 2.5, .30, 'brass', 11), (-.62, 2.86, .22, 'steel', 9), (.98, 2.6, .34, 'copper', 12))]; s.box((0, .06, .62), (2.2, .12, 1.3), 'iron', bevel=.02)


# ------------------------------------------------------------------ seats round the rug
def _settee(s, i, w):
    """A seat w wide facing +z, its cushions' top at y .46: a sofa or an armchair of the style."""
    x = w / 2; n = max(1, int(round(w / .9)))
    if i == 0:
        s.box((0, .22, 0), (w + .24, .20, .84), 'padd', bevel=.04); [s.tube([(q * (x + .02), .12, .32 * e), (q * (x + .02), 0, .34 * e)], [.05, .035], 'timbt', n=5) for q in (-1, 1) for e in (-1, 1)]; [cushion(s, ((k - (n - 1) / 2) * w / n, .40, .06), w / n - .02, .18, .74, 'pad') for k in range(n)]; s.rings([[(a * (x + .16), y, z) for a, z in ((-1, -.44), (1, -.44), (1, -.20 - .02 * k), (-1, -.20 - .02 * k))] for k, y in enumerate((.25, .7, 1.02))], 'pad', crease=40); s.tube([(-x - .18, 1.02, -.34), (x + .18, 1.02, -.34)], .12, 'pad', n=8); [ball(s, (a, y, -.20), .028, 'gold', 5, 3) for a in np.linspace(-x + .12, x - .12, 3 * n) for y in (.66, .86)]
        for q in (-1, 1):
            s.box((q * (x + .10), .42, -.02), (.18, .40, .80), 'pad', bevel=.04); s.tube([(q * (x + .12), .64, -.40), (q * (x + .12), .64, .40)], .12, 'pad', n=8); s.ringtube((q * (x + .12), .64, .41), .06, .018, 'gold', n=8, k=4)
    elif i == 1:
        s.tube([(-x - .12, .22, 0), (x + .12, .22, 0)], .34, 'barkt', n=9, flat=(1, .62), cap0='cut', cap1='cut'); [cushion(s, ((k - (n - 1) / 2) * w / n, .40, .04), w / n - .04, .18, .62, 'pad', (0, 5 * (-1) ** k, 0)) for k in range(n)]; [s.tube(bend([(a, .2, -.24), (a * 1.03, .7, -.34), (a * .98, 1.08 + .1 * math.cos(a * 4), -.40)], 3), .055, 'barkt', n=6) for a in np.linspace(-x, x, 2 * n + 1)]; [s.tube([(-x - .06, y, -.33 - .04 * j), (x + .06, y + .03, -.33 - .04 * j)], .045, 'barkt', n=5) for j, y in enumerate((.70, .98))]; [cushion(s, ((k - (n - 1) / 2) * w / n, .72, -.24), w / n * .7, .44, .16, 'padd', (-14, 0, 6 * (-1) ** k)) for k in range(n)]; [clump(s, (q * (x + .05), .30, .28), .24, n=6, b=3) for q in (-1, 1)]
    elif i == 2:
        s.box((0, .30, 0), (w + .10, .10, .74), 'timb', bevel=.02); [s.box((q * (x + .02), .32, 0), (.09, .64, .78), 'timby', bevel=.02) for q in (-1, 1)]; [s.box((0, y, -.34 - .06 * j), (w + .10, .16, .05), 'timb', bevel=.01) for j, y in enumerate((.58, .78, .98))]
        for k in range(n):
            c = (k - (n - 1) / 2) * w / n; cushion(s, (c, .41, .04), w / n - .04, .14, .68, 'pad'); [s.box((c + (j - 1) * w / n * .28, .478, .04), (.07, .012, .62), 'white') for j in range(3)]; cushion(s, (c, .72, -.24), w / n * .74, .42, .14, 'white', (-14, 0, 0)); s.box((c, .72, -.165), (w / n * .50, .10, .02), 'pad', rot=(-14, 0, 0))
        [s.tube(bend([(q * (x + .02), .64, .36), (q * (x + .12), .74, .20), (q * (x + .02), .64, 0), (q * (x + .12), .76, -.2), (q * (x + .02), 1.02, -.42)], 8), .03, 'rope', n=5) for q in (-1, 1)]; [ball(s, (q * (x + .02), .70, .36), .07, 'gold') for q in (-1, 1)]
    elif i == 3:
        A = np.linspace(-math.pi * .80, -math.pi * .20, 9); R = x + .32
        s.rings([[(q * math.cos(a), y, .55 + q * math.sin(a) * .72 + z) for q, y, z in ((R - .10, .20, 0), (R + .12, .24, 0), (R + .16, 1.02 - .3 * abs(math.cos(a)), 0), (R + .02, 1.06 - .3 * abs(math.cos(a)), 0), (R - .12, .46, 0))] for a in A], 'pad', crease=50); s.rings([s.ring((0, y, .06), a, b, 12, power=2.6) for y, a, b in ((.10, x + .02, .36), (.18, x + .12, .44), (.36, x + .12, .44), (.46, x + .02, .38))], 'padd', crease=40, cap1='pad'); [s.spike((q * (x + .22), .66, .28), (q * (x + .34), .98, .46), .09, 'gold', n=6, steps=2) for q in (-1, 1)]; [star(s, ((k - (n - 1) / 2) * w / n, .74, -.18), .16, 'gold', .04, (-10, 0, 14 * k)) for k in range(n)]; [ball(s, (q * x * .7, .06, .06 + e * .24), .07, 'gold') for q in (-1, 1) for e in (-1, 1)]
    elif i == 4:
        s.box((0, .28, 0), (w + .16, .10, .78), 'iron', bevel=.02); [s.tube(bend([(q * (x + .04), .28, .34), (q * (x + .10), .12, .38), (q * (x + .04), 0, .42)], 3), .04, 'iron', n=5) for q in (-1, 1)]; [s.tube([(q * (x + .04), .28, -.36), (q * (x + .06), 0, -.42)], .04, 'iron', n=5) for q in (-1, 1)]; [cushion(s, ((k - (n - 1) / 2) * w / n, .40, .04), w / n - .03, .16, .70, 'pad') for k in range(n)]; s.box((0, .74, -.36), (w, .60, .12), 'leather', rot=(-8, 0, 0), bevel=.03); [ball(s, (a, y, -.29 - (y - .74) * .14), .026, 'gold', 5, 3) for a in np.linspace(-x + .08, x - .08, 4 * n) for y in (.50, .98)]; [s.spike((a, 1.02, -.41), (a, 1.34, -.46), .06, 'iron', n=4, steps=1) for a in np.linspace(-x, x, 2 * n + 1)]; [(s.tube([(q * (x + .06), .62, .36), (q * (x + .06), .66, -.38)], .055, 'iron', n=5), s.tube([(q * (x + .06), .28, .34), (q * (x + .06), .62, .36)], .035, 'iron', n=5), ball(s, (q * (x + .06), .64, .40), .08, 'gold')) for q in (-1, 1)]
    elif i == 5:
        [s.tube(bend([(q * (x + .02), .05, -.52), (q * (x + .02), .04, .30), (q * (x + .02), .16, .56), (q * (x + .02), .40, .50)], 6), .04, 'steel', n=5) for q in (-1, 1)]; [s.tube([(q * (x + .02), .05, z), (q * (x + .02), .28, z)], .03, 'steel', n=4) for q in (-1, 1) for z in (-.3, .22)]; s.box((0, .30, 0), (w + .16, .10, .78), 'iced', bevel=.03); s.slab([(-x - .10, 0), (x + .10, 0), (x + .14, .62), (x * .6, .78), (0, .70), (-x * .6, .78), (-x - .14, .62)], .10, 'ice', c=(0, .34, -.38), rot=(-8, 0, 0)); [s.box((q * (x + .06), .48, -.04), (.10, .34, .66), 'ice', bevel=.03) for q in (-1, 1)]
        for k in range(n):
            c = (k - (n - 1) / 2) * w / n; cushion(s, (c, .41, .04), w / n - .02, .16, .68, 'pad'); s.blob((c, .60, -.26), (w / n * .46, .26, .13), 'snow', n=9, k=5); s.blob((c + .1, .47, .28), (w / n * .34, .07, .22), 'snow', n=8, k=3)
    elif i == 6:
        s.box((0, .26, 0), (w + .12, .14, .74), 'timbd', bevel=.02); [leg(s, (q * (x - .02), .24, e * .30), (q * (x + .06), 0, e * .36), .045) for q in (-1, 1) for e in (-1, 1)]; [cushion(s, ((k - (n - 1) / 2) * w / n, .39, .04), w / n - .03, .18, .68, 'pad') for k in range(n)]
        for k in range(n):
            c = (k - (n - 1) / 2) * w / n; h_ = w / n / 2; s.slab([(-h_, 0), (h_, 0), (h_, .72), (h_ * .55, 1.02), (0, 1.26), (-h_ * .55, 1.02), (-h_, .72)], .10, 'timbd', c=(c, .36, -.34), rot=(-6, 0, 0)); s.slab([(-h_ * .72, .06), (h_ * .72, .06), (h_ * .72, .68), (0, 1.02), (-h_ * .72, .68)], .05, 'velvet', c=(c, .38, -.29), rot=(-6, 0, 0)); s.spike((c, 1.60, -.46), (c, 1.86, -.48), .045, 'gold', n=4, steps=1)
        [(s.tube(bend([(q * (x + .02), .62, -.34), (q * (x + .08), .66, 0), (q * (x + .04), .60, .30), (q * (x + .10), .48, .34)], 5), .05, 'timbt', n=5), s.tube([(q * (x + .03), .30, .30), (q * (x + .05), .60, .28)], .035, 'timbt', n=5)) for q in (-1, 1)]
    else:
        s.box((0, .26, 0), (w + .14, .10, .74), 'copper', bevel=.02); [s.ringtube((q * x * .85, .05 + .045 * k, e * .28), .06, .016, 'steel', n=8, k=4, rot=(90, 0, 0)) for q in (-1, 1) for e in (-1, 1) for k in range(5)]; [cushion(s, ((k - (n - 1) / 2) * w / n, .39, .04), w / n - .03, .18, .70, 'pad') for k in range(n)]; [cushion(s, ((k - (n - 1) / 2) * w / n, .74, -.28), w / n - .05, .54, .18, 'padd', (-10, 0, 0)) for k in range(n)]; s.tube([(-x - .05, .30, -.36), (-x - .05, 1.08, -.44), (x + .05, 1.08, -.44), (x + .05, .30, -.36)], .045, 'brass', n=6); [gear(s, (q * (x + .10), .50, 0), .24, m, 10, .05, (0, 90, 0)) for q, m in ((-1, 'brass'), (1, 'copper'))]; [s.tube([(q * (x + .08), .66, -.42), (q * (x + .08), .68, .34)], .05, 'timbt', n=6) for q in (-1, 1)]


@prop(F, 128, n=8, ground=None)
def DormSofa(s, i):
    """Seats before the hearth: a settee for two with its back to the door's side, an armchair, a pouffe and a low table, in the style's own way."""
    dmats(s)
    with s.at(*SOFA):
        with s.at((0, 0, -1.45)):
            _settee(s, i, 1.8)
        with s.at((1.66, 0, .10), (0, -90, 0)):
            _settee(s, i, .80)
        with s.at((-1.52, 0, .20)):          # a pouffe
            if i in (0, 4, 6): s.rings([s.ring((0, y, 0), a, a, 12) for y, a in ((.04, .30), (.14, .37), (.30, .37), (.40, .30))], 'pad', crease=60); ball(s, (0, .41, 0), .04, 'gold'); [ball(s, (.24 * math.cos(a), .04, .24 * math.sin(a)), .06, ('timb', '', '', '', 'iron', '', 'timbd')[i]) for a in (.6, 2.2, 3.8, 5.4)]
            elif i == 1: s.tube([(0, 0, 0), (0, .30, 0)], [.16, .13], 'white', n=8); s.rings([s.ring((0, y, 0), a, a, 11) for y, a in ((.28, .16), (.26, .38), (.36, .39), (.46, .26), (.50, .05))], 'pad', crease=60); [s.blob((.22 * math.cos(a), .44, .22 * math.sin(a)), (.07, .04, .07), 'white', n=6, k=3) for a in (.4, 2.4, 4.4)]
            elif i == 2: s.tube([(0, 0, 0), (0, .16, 0), (0, .34, 0), (0, .42, 0)], [.26, .32, .32, .27], 'woodt', n=10); [s.belt((0, y, 0), .315, .315, .05, .015, 'iron', n=10) for y in (.12, .34)]; cushion(s, (0, .46, 0), .54, .12, .54, 'pad')
            elif i == 3: s.slab(star5(.46, 5, .60), .30, 'pad', c=(0, .22, 0), rot=(90, 0, 0)); star(s, (0, .39, 0), .20, 'gold', .03, (90, 0, 0))
            elif i == 5: s.blob((0, .20, 0), (.38, .22, .38), 'snow', n=11, k=5); s.blob((0, .32, 0), (.26, .10, .26), 'pad', n=9, k=4)
            else: [s.ringtube((0, .06 + .055 * k, 0), .22, .02, 'steel', n=10, k=4, rot=(90, 0, 0)) for k in range(5)]; s.rings([s.ring((0, y, 0), a, a, 12) for y, a in ((.32, .32), (.36, .35), (.44, .34), (.46, .28))], 'pad', crease=50); s.belt((0, .36, 0), .355, .355, .04, .015, 'brass', n=12)
        with s.at((0, 0, .10)):              # the low table, and what's on it
            if i == 0: [bk(s, (0, .07 * k, 0), .62 - .02 * (k % 3), .07, .84 - .03 * (k % 2), 'b%d' % (k % 7), 9 * (-1) ** k) for k in range(5)]; s.box((0, .38, 0), (.86, .05, 1.10), 'timb', bevel=.02); top = .41
            elif i == 1: s.rings([s.ring((0, y, 0), a, a, 11) for y, a in ((0, .56), (.08, .44), (.30, .40), (.36, .44))], 'barky', crease=40, cap1='cut'); s.ringtube((0, .365, 0), .24, .010, 'barkt', n=12, k=3, rot=(90, 0, 0)); top = .37
            elif i == 2: [s.box((0, y, z), (1.0, .11, .05), 'timb') for y in (.08, .24) for z in (-.34, .34)]; [s.box((x, .18, 0), (.05, .34, .66), 'timbd') for x in (-.46, .46)]; s.box((0, .36, 0), (1.06, .05, .76), 'timb', bevel=.01); top = .385
            elif i == 3: s.ringtube((0, .20, 0), .44, .03, 'gold', n=16, k=5, rot=(62, 0, 0)); s.ringtube((0, .20, 0), .44, .03, 'gold', n=16, k=5, rot=(118, 40, 0)); ball(s, (0, .20, 0), .13, 'glow', 9, 6); s.rings([s.ring((0, y, 0), .54, .54, 16) for y in (.37, .41)], 'navy', crease=20); top = .41
            elif i == 4: s.rings([[(a * w, y, b * w * .8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .42), (.10, .38), (.20, .24), (.28, .26), (.34, .50))], 'iron', crease=20); s.box((0, .38, 0), (1.12, .08, .86), 'stone', bevel=.02); top = .42
            elif i == 5: s.rings([[(a * w, y, b * w * .74) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .50), (.30, .56), (.38, .50))], 'iced', crease=20, cap1='ice'); [s.blob((.18 * math.cos(a), .14, .12 * math.sin(a)), .05, 'coral', n=6, k=3) for a in (1, 3, 5)]; top = .385
            elif i == 6: [(s.blob((x, .10, z), (.09, .10, .10), 'bone', n=7, k=4), s.tube([(x, .18, z), (x * .8, .32, z * .8)], .04, 'timbt', n=5)) for x, z in ((-.36, -.26), (.36, -.26), (-.36, .26), (.36, .26))]; s.slab([(-.62, 0), (-.40, .40), (.40, .40), (.62, 0), (.40, -.40), (-.40, -.40)], .06, 'timbd', c=(0, .36, 0), rot=(90, 0, 0)); top = .39
            else: s.tube([(0, 0, 0), (0, .32, 0)], [.18, .07], 'iron', n=8); gear(s, (0, .35, 0), .58, 'brass', 16, .06, (90, 0, 0), 'copper') if False else s.slab([(q_ * math.cos(a), q_ * math.sin(a)) for k in range(14) for q_, a in ((.50, TAU * (k - .25) / 14), (.58, TAU * (k - .15) / 14), (.58, TAU * (k + .15) / 14), (.50, TAU * (k + .25) / 14))], .06, 'brass', c=(0, .36, 0), rot=(90, 0, 0)); s.ringtube((0, .39, 0), .34, .02, 'copper', n=14, k=4, rot=(90, 0, 0)); top = .39
            with s.at((-.12, top, .10)):
                s.tube([(0, 0, 0), (0, .05, 0), (0, .12, 0), (0, .17, 0)], [.08, .12, .11, .05], ('white', 'mossy', 'sky', 'navy', 'red', 'white', 'plum', 'copper')[i], n=9); ball(s, (0, .19, 0), .025, 'gold', 5, 3); s.tube(bend([(.10, .06, 0), (.17, .09, 0), (.20, .17, 0)], 3), [.03, .024, .018, .014], ('white', 'mossy', 'sky', 'navy', 'red', 'white', 'plum', 'copper')[i], n=5); s.ringtube((-.13, .10, 0), .045, .012, 'gold', n=8, k=4)
            [mug(s, (x, top, z), m, .042, .08, 'amber') for x, z, m in ((.22, .22, 'white'), (.20, -.22, 'pad'))]; bk(s, (-.18, top, -.26), .17, .04, .24, 'b%d' % ((i + 2) % 7), 22)


# ------------------------------------------------------------------ light
@prop(F, 128, n=8, ground=None)
def DormLamp(s, i):
    """The room's light: something hung over the rug, a lamp by the bed, one by the door. 0 a wheel of candles, 1 jars of fireflies, 2 a ship's lantern and glass floats, 3 the moon and its stars, 4 iron fire baskets, 5 a snowflake, 6 a candelabrum with bats, 7 bulbs on copper pipe. Slot Glow."""
    dmats(s); hx, hz = 1.35, 2.9
    with s.at((hx, TOP, hz)):
        if i == 0:
            s.tube([(0, 0, 0), (0, -.75, 0)], .02, 'iron', n=4); s.ringtube((0, -1.15, 0), .62, .05, 'timbt', n=16, k=5, rot=(90, 0, 0)); [s.tube([(.6 * math.cos(a), -1.12, .6 * math.sin(a)), (0, -.75, 0)], .012, 'iron', n=3) for a in np.linspace(0, TAU, 5)[:-1]]; [(s.tube([(.62 * math.cos(a), -1.12, .62 * math.sin(a)), (.62 * math.cos(a), -.92, .62 * math.sin(a))], .035, 'wax', n=6), s.tube([(.62 * math.cos(a), -.92, .62 * math.sin(a)), (.62 * math.cos(a), -.86, .62 * math.sin(a)), (.62 * math.cos(a), -.76, .62 * math.sin(a))], [.015, .032, .001], 'glow', n=5)) for a in np.linspace(0, TAU, 9)[:-1]]; ball(s, (0, -1.18, 0), .10, 'gold')
        elif i == 1:
            for k, (x, z, l) in enumerate(((0, 0, 1.1), (.34, .10, .75), (-.30, .18, .9), (.10, -.34, .6), (-.22, -.24, 1.3))):
                s.tube([(x * .4, 0, z * .4), (x, -l, z)], .010, 'rope', n=3); s.tube([(x, -l - .30, z), (x, -l - .26, z), (x, -l - .08, z), (x, -l - .02, z)], [.10, .13, .13, .08], 'glass', n=8) if False else None; s.tube([(x, -l - .04, z), (x, -l, z)], .075, 'cut', n=8); s.ringtube((x, -l - .30, z), .11, .012, 'white', n=10, k=3, rot=(90, 0, 0)); [s.tube([(x + .10 * math.cos(a), -l - .30, z + .10 * math.sin(a)), (x + .12 * math.cos(a), -l - .16, z + .12 * math.sin(a)), (x + .07 * math.cos(a), -l - .04, z + .07 * math.sin(a))], .008, 'white', n=3) for a in np.linspace(0, TAU, 6)[:-1]]; [ball(s, (x + .05 * math.cos(q * 2.4), -l - .12 - .06 * q, z + .05 * math.sin(q * 2.4)), .032, 'glow', 5, 3) for q in range(3)]
            [clump(s, (x, -.06, z), .30, n=6, b=3) for x, z in ((0, 0), (.3, .2), (-.3, -.1))]
        elif i == 2:
            s.tube([(0, 0, 0), (0, -.55, 0)], .02, 'rope', n=4)
            with s.at((0, -1.25, 0)):
                s.tube([(0, 0, 0), (0, .05, 0)], [.20, .18], 'brass', n=8); s.tube([(0, .05, 0), (0, .28, 0), (0, .46, 0)], [.14, .17, .13], 'glow', n=8); [s.tube([(.17 * math.cos(a), .04, .17 * math.sin(a)), (.18 * math.cos(a), .48, .18 * math.sin(a))], .016, 'brass', n=4) for a in np.linspace(0, TAU, 7)[:-1]]; s.tube([(0, .46, 0), (0, .52, 0), (0, .66, 0)], [.22, .20, .05], 'brass', n=8); s.ringtube((0, .72, 0), .06, .014, 'brass', n=8, k=4)
            [(s.tube([(x * .5, 0, z * .5), (x, -l, z)], .008, 'rope', n=3), ball(s, (x, -l - .13, z), .14, m, 9, 6), [s.ringtube((x, -l - .13, z), .143, .008, 'rope', n=10, k=3, rot=(90 * q, 90 * (1 - q), 0)) for q in (0, 1)]) for x, z, l, m in ((.55, .2, .7, 'sky'), (-.5, .3, .9, 'lime'), (.1, -.55, .6, 'teal'))]
        elif i == 3:
            s.tube([(0, 0, 0), (0, -.6, 0)], .010, 'gold', n=3); s.slab([(1.2 * x, 1.2 * y) for x, y in crescent(.42, .30, 13)], .12, 'glow', c=(0, -1.02, 0), rot=(0, 90, 14)); s.ringtube((0, -.62, 0), .72, .014, 'gold', n=18, k=4, rot=(90, 0, 0)); [(s.tube([(.72 * math.cos(a), -.62, .72 * math.sin(a)), (.72 * math.cos(a), -.62 - l, .72 * math.sin(a))], .006, 'gold', n=3), star(s, (.72 * math.cos(a), -.72 - l, .72 * math.sin(a)), .12, 'glow', .04, (0, math.degrees(-a) + 90, 0))) for a, l in zip(np.linspace(0, TAU, 8)[:-1], (.3, .6, .2, .5, .35, .7, .25))]; [s.tube([(0, -.1, 0), (.72 * math.cos(a), -.62, .72 * math.sin(a))], .006, 'gold', n=3) for a in (.5, 2.6, 4.7)]
        elif i == 4:
            for k, (x, z, l) in enumerate(((-.42, 0, .9), (.42, .1, 1.1))):
                [s.ringtube((x, -.06 - .11 * j, z), .045, .012, 'iron', n=6, k=3, rot=(0, 90 * (j % 2), 0)) for j in range(int(l / .11))]
                with s.at((x, -l - .42, z)):
                    [s.tube([(.20 * math.cos(a), .20, .20 * math.sin(a)), (.17 * math.cos(a), .02, .17 * math.sin(a)), (0, -.08, 0)], .016, 'iron', n=4) for a in np.linspace(0, TAU, 9)[:-1]]; s.ringtube((0, .20, 0), .21, .02, 'iron', n=12, k=4, rot=(90, 0, 0)); [s.tube([(.20 * math.cos(a), .20, .20 * math.sin(a)), (0, .44, 0)], .012, 'iron', n=3) for a in (0, 2.1, 4.2)]; s.blob((0, .06, 0), (.15, .08, .15), 'ember', n=8, k=3); [s.tube([(q * .06, .08, 0), (q * .07, .22, .02), (q * .05, .38, 0)], [.06, .055, .002], 'glow', n=5) for q in (-1, 0, 1)]
            s.box((0, -.05, .05), (1.3, .08, .14), 'iron', bevel=.01)
        elif i == 5:
            s.tube([(0, 0, 0), (0, -.7, 0)], .012, 'steel', n=3)
            for a in range(0, 360, 60):
                with s.at((0, -.95, 0), (0, a, 0)):
                    s.tube([(.08, 0, 0), (.74, 0, 0)], .035, 'ice', n=5); [s.tube([(x, 0, 0), (x + .16, 0, q * .18)], .025, 'ice', n=4) for x in (.32, .52) for q in (-1, 1)]; s.gem((.76, -.10, 0), .06, .34, 'glow', n=5); s.gem((.42, -.16, 0), .045, .26, 'ice', n=5)
            ball(s, (0, -.95, 0), .15, 'glow', 9, 6); s.gem((0, -1.22, 0), .08, .46, 'ice', n=6); [s.tube([(0, -.6, 0), (.5 * math.cos(a), -.93, .5 * math.sin(a))], .007, 'steel', n=3) for a in (0, 2.1, 4.2)]
        elif i == 6:
            s.tube([(0, 0, 0), (0, -.55, 0), (0, -1.25, 0)], [.02, .03, .05], 'timbt', n=5); ball(s, (0, -1.30, 0), .10, 'gold')
            for a in np.linspace(0, TAU, 7)[:-1]:
                c, d = math.cos(a), math.sin(a); s.tube(bend([(0, -1.0, 0), (.30 * c, -1.26, .30 * d), (.58 * c, -1.12, .58 * d), (.62 * c, -.98, .62 * d)], 5), .022, 'timbt', n=4); s.tube([(.62 * c, -.98, .62 * d), (.62 * c, -.95, .62 * d)], .07, 'gold', n=7); s.tube([(.62 * c, -.95, .62 * d), (.62 * c, -.78, .62 * d)], .03, 'wax', n=5); s.tube([(.62 * c, -.78, .62 * d), (.62 * c, -.73, .62 * d), (.62 * c, -.63, .62 * d)], [.012, .03, .001], 'glow', n=5)
            for x, y, z, a in ((-.7, -.5, .3, 30), (.6, -.35, -.35, 200), (.2, -.7, .75, 100)):
                with s.at((x, y, z), (0, a, 0)):
                    s.blob((0, 0, 0), (.045, .07, .045), 'char', n=6, k=4); [s.slab([(0, .02), (q * .12, .09), (q * .26, .05), (q * .22, -.03), (q * .14, .0), (q * .08, -.05)], .010, 'plum', c=(0, 0, 0)) for q in (-1, 1)]; [ball(s, (q * .018, .03, .042), .009, 'glow', 4, 3) for q in (-1, 1)]
        else:
            s.tube([(-.62, -.06, 0), (.62, -.06, 0)], .05, 'copper', n=6); [s.belt((x, -.06, 0), .06, .06, .05, .02, 'brass', n=6) if False else ball(s, (x, -.06, 0), .08, 'brass') for x in (-.62, 0, .62)]
            for x, l in ((-.62, .75), (0, 1.05), (.62, .6)):
                s.tube([(x, -.06, 0), (x, -l, 0)], .025, 'copper', n=5); s.tube([(x, -l - .10, 0), (x, -l, 0)], [.05, .04], 'brass', n=7); s.tube([(x, -l - .34, 0), (x, -l - .30, 0), (x, -l - .20, 0), (x, -l - .10, 0)], [.03, .10, .11, .04], 'glow', n=8); s.ringtube((x, -l - .22, 0), .135, .010, 'brass', n=10, k=3); s.ringtube((x, -l - .22, 0), .135, .010, 'brass', n=10, k=3, rot=(0, 90, 0))
            gear(s, (0, -.22, .10), .20, 'brass', 10)
    for (x, y, z), a in (((-4.78, STEP, 5.98), 0), ((-4.72, 0, .62), 0)):          # by the bed on a small table; by the door on a tall one
        h_ = .62 if y else 1.0; tm = ('timb', 'barky', 'timb', 'timb', 'iron', 'ice', 'timbd', 'brass')[i]
        with s.at((x, y, z)):
            s.tube([(0, 0, 0), (0, .05, 0), (0, .10, 0), (0, h_ - .06, 0)], [.18, .16, .05, .045], tm, n=8); s.rings([s.ring((0, q, 0), .25, .25, 12) for q in (h_ - .05, h_)], tm if i != 1 else 'cut', crease=20)
            with s.at((0, h_, 0)):
                if i == 0: s.tube([(0, 0, 0), (0, .03, 0), (0, .26, 0)], [.09, .03, .018], 'brass', n=7); s.tube([(-.17, .30, 0), (.17, .30, 0)], .085, 'glow', n=8, flat=(1, 1)); ball(s, (0, .40, 0), .02, 'gold')
                elif i == 1: s.tube([(0, 0, 0), (0, .24, 0)], [.05, .035], 'white', n=7); s.rings([s.ring((0, q, 0), a_, a_, 11) for q, a_ in ((.20, .05), (.19, .17), (.27, .16), (.36, .06))], 'glow', crease=60)
                elif i == 2: s.tube([(0, 0, 0), (0, .30, 0)], [.09, .06], 'white', n=9); s.belt((0, .15, 0), .078, .078, .07, .004, 'red', n=9); s.tube([(0, .30, 0), (0, .40, 0)], .05, 'glow', n=8); s.spike((0, .40, 0), (0, .50, 0), .07, 'red', n=8, steps=1)
                elif i == 3: s.tube([(0, 0, 0), (0, .03, 0), (0, .14, 0)], [.09, .03, .015], 'gold', n=7); star(s, (0, .30, 0), .18, 'glow', .08, (0, 30, 0))
                elif i == 4: s.rings([s.ring((0, q, 0), a_, a_, 9) for q, a_ in ((0, .10), (.04, .08), (.08, .11))], 'iron', crease=30); s.blob((0, .22, 0), (.12, .16, .12), 'glow', n=9, k=6); [s.blob((.10 * math.cos(b), .14 + .05 * q, .10 * math.sin(b)), (.05, .05, .05), 'red', n=5, k=3) for q in range(3) for b in (q, q + 2.1, q + 4.2)]
                elif i == 5: [s.gem((.05 * math.cos(b), .16, .05 * math.sin(b)), .055, l, 'glow', n=5, rot=(math.degrees(.25) * math.sin(b), 0, -math.degrees(.25) * math.cos(b))) for b, l in ((0, .36), (2.1, .46), (4.2, .30))]
                elif i == 6: s.blob((0, .11, 0), (.10, .11, .12), 'bone', n=9, k=5); [ball(s, (q * .04, .11, .11), .026, 'glow', 5, 3) for q in (-1, 1)]; s.tube([(0, .21, 0), (0, .34, 0)], .035, 'wax', n=6); s.tube([(0, .34, 0), (0, .39, 0), (0, .48, 0)], [.012, .03, .001], 'glow', n=5)
                else: s.tube([(0, 0, 0), (0, .06, 0)], .10, 'copper', n=8); s.tube([(0, .06, 0), (0, .10, 0), (0, .22, 0), (0, .30, 0)], [.04, .10, .11, .03], 'glow', n=8); [s.ringtube((0, .19, 0), .14, .010, 'brass', n=10, k=3, rot=(0, q, 0)) for q in (0, 90)]

# ------------------------------------------------------------------ what's on the walls
WALLS = dict(portrait=((W, 2.35, .92), (0, -90, 0)), tall=((W, 2.25, 5.02), (0, -90, 0)), desk=((W, 3.02, 7.3), (0, -90, 0)), side=((-W, 2.35, 5.25), (0, 90, 0)), door=((-4.58, 2.35, 0), (0, 0, 0)), wide=((-.45, 3.05, 0), (0, 0, 0)))


def frame(s, w, h, back='cream', m='gold', b=.05, mat=None):
    s.box((0, 0, .02), (w, h, .03), back); s.tube([(x, y, .035) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2))], b, m, n=4)


def dab(s, x, y, rx, ry, m, z=.045, n=8, rot=0):
    c, d = math.cos(math.radians(rot)), math.sin(math.radians(rot)); quadz(s, [(x + rx * math.cos(a) * c - ry * math.sin(a) * d, y + rx * math.cos(a) * d + ry * math.sin(a) * c, z) for a in np.linspace(0, TAU, n + 1)[:-1]], m, (0, 0, 1))


def poly(s, P, m, z=.045):
    quadz(s, [(x, y, z) for x, y in P], m, (0, 0, 1))


@prop(F, 128, n=8, ground=None)
def DormArt(s, i):
    """Six things on the walls: a portrait by the hearth, something tall by the step, something over the desk, by the bed, by the door, over the board. 0 a scholar's, 1 pressed leaves and a wreath, 2 the sea's, 3 the sky's, 4 a smith's shields, 5 winter's, 6 a family of bats, 7 plans and clocks."""
    dmats(s); at = lambda k: s.at(*WALLS[k])
    if i == 0:
        with at('portrait'):       # an owl in a ruff
            frame(s, .86, 1.10, 'navy'); dab(s, 0, -.30, .32, .26, 'plum', .040); dab(s, 0, -.02, .20, .24, 'tan', .045); dab(s, 0, -.24, .24, .07, 'white', .050); [dab(s, q * .08, .04, .075, .075, 'cream', .050) for q in (-1, 1)]; [dab(s, q * .08, .04, .035, .035, 'ink', .054) for q in (-1, 1)]; poly(s, [(-.03, -.02), (.03, -.02), (0, -.10)], 'amber', .056); [poly(s, [(q * .10, .18), (q * .19, .16), (q * .20, .34)], 'tan', .046) for q in (-1, 1)]
        with at('tall'):           # a diploma with ribbons
            frame(s, .62, .84, 'page', 'timbt'); [s.box((0, .26 - .09 * k, .04), (.40 - .06 * (k % 2), .018, .006), 'ink') for k in range(6)]; ball(s, (.16, -.28, .05), (.06, .06, .02), 'red', 8, 3); [s.slab([(-.02, 0), (.03, 0), (.04, -.14), (.0, -.11), (-.04, -.14)], .006, 'red', c=(.16 + .02 * q, -.32, .045), rot=(0, 0, 12 * q)) for q in (-1, 1)]
        with at('desk'):           # a map of a round island
            frame(s, 1.5, .78, 'tan', 'timbt'); dab(s, -.1, 0, .30, .26, 'lime', .040, 11); dab(s, -.05, .05, .12, .10, 'green', .044, 7); dab(s, .42, .10, .10, .07, 'lime', .040, 7); dab(s, -.52, -.18, .08, .06, 'lime', .040, 7); [s.box((-.44 + .11 * k, -.24 + .05 * math.sin(k), .045), (.06, .015, .005), 'red', rot=(0, 0, 20 * math.sin(k))) for k in range(6)]; star(s, (.55, -.22, .045), .09, 'navy', .008, n=4)
        with at('side'):           # pennants
            [s.slab([(-.16, 0), (.16, 0), (.13, -.62), (0, -.78), (-.13, -.62)], .03, m, c=(x, y, .04)) for x, y, m in ((-.20, .42, 'pad'), (.20, .30, 'gold'))]; star(s, (-.20, .10, .07), .10); star(s, (.20, -.02, .07), .10, 'pad')
        with at('door'):           # a hat and scarf on pegs
            s.box((0, .28, .03), (.74, .12, .05), 'timb', bevel=.01); [s.tube([(x, .28, .05), (x, .32, .16)], .02, 'gold', n=4) for x in (-.22, .22)]; s.rings([s.ring((-.22, y, .20), a, a, 10) for y, a in ((.20, .20), (.22, .20), (.23, .11))], 'pad', crease=30); s.tube([(-.22, .22, .20), (-.21, .40, .20), (-.14, .52, .20)], [.11, .06, .005], 'pad', n=8); [s.tube([(.22 + .05 * q, .30, .14), (.22 + .09 * q, -.42 - .08 * q, .10)], .05, ('red', 'amber')[q > 0], n=5, flat=(1, .4)) for q in (-1, 1)]
        with at('wide'):
            [s.slab([(-.13, 0), (.13, 0), (0, -.24)], .02, ('pad', 'gold', 'white')[k % 3], c=(-1.2 + .30 * k, .16 - .10 * math.sin(math.pi * k / 8), .05)) for k in range(9)]; s.tube([(-1.35 + .3 * k, .18 - .10 * math.sin(math.pi * k / 9), .04) for k in range(10)], .010, 'rope', n=3)
    elif i == 1:
        with at('portrait'):
            frame(s, .80, 1.02, 'cream', 'barkt'); s.tube([(0, -.38, .045), (.02, .30, .045)], .012, 'green', n=4); [poly(s, [(0, -.24 + .12 * k), (q * .14, -.10 + .12 * k), (q * .20, .02 + .12 * k), (q * .05, -.06 + .12 * k)], ('lime', 'green')[k % 2], .046) for k in range(4) for q in (-1, 1)]; dab(s, .02, .34, .09, .09, 'amber', .05); dab(s, .02, .34, .04, .04, 'tan', .054)
        with at('tall'):           # an embroidery hoop
            [(s.ringtube((x, y, .04), r, .022, 'cut', n=14, k=4), dab(s, x, y, r, r, m, .03, 14), [dab(s, x + r * .45 * math.cos(a), y + r * .45 * math.sin(a), r * .20, r * .20, c, .045, 6) for a, c in zip(np.linspace(0, TAU, 6)[:-1], ('coral', 'amber', 'pink', 'sky', 'plum'))]) for x, y, r, m in ((0, .26, .24, 'cream'), (.12, -.22, .17, 'sky'), (-.20, -.36, .12, 'lime'))]
        with at('desk'):           # a wreath
            [clump(s, (.34 * math.cos(a), .34 * math.sin(a) * .9, .05), .16, n=5, b=2) for a in np.linspace(0, TAU, 11)[:-1]]; [ball(s, (.34 * math.cos(a), .31 * math.sin(a), .14), .035, ('red', 'amber')[k % 2], 5, 3) for k, a in enumerate(np.linspace(.3, TAU + .3, 8)[:-1])]
        with at('side'):           # herbs hung up to dry
            s.tube([(-.36, .40, .06), (.36, .40, .06)], .025, 'barkt', n=5); [(s.tube([(x, .40, .07), (x, .16, .09)], .012, 'rope', n=3), s.spike((x, .22, .09), (x, -.24 - .05 * k, .09), .035, 'green', n=5, steps=1), [ball(s, (x + .06 * math.cos(a), -.18 - .05 * k + .05 * math.sin(a * 2), .10), .045, m, 5, 3) for a in (0, 1.6, 3.2, 4.8)]) for k, (x, m) in enumerate(((-.24, 'plum'), (0, 'amber'), (.24, 'pink')))]
        with at('door'):
            s.box((0, .10, .05), (.56, .08, .10), 'cut', bevel=.02); [(s.tube([(x, .14, .06), (x, .28, .06)], .055, m, n=7), clump(s, (x, .30, .07), .13, n=5, b=2)) for x, m in ((-.16, 'coral'), (.14, 'sky'))]; [s.tube([(q * .20, .08, .06), (q * .14, .42, .02)], .010, 'rope', n=3) for q in (-1, 1)]
        with at('wide'):           # ivy and little lights
            P = [(-1.3 + .26 * k, .14 - .07 * math.sin(k * 1.3), .06) for k in range(11)]; s.tube(P, .02, 'green', n=4); [clump(s, p, .15, n=4, b=2) for p in P[::2]]; [ball(s, np.array(p) - [0, .10, 0], .032, 'glow', 5, 3) for p in P[1::2]]
    elif i == 2:
        with at('portrait'):       # a ship under sail
            frame(s, 1.0, .82, 'sky', 'rope', .05); poly(s, [(-.48, -.39), (.48, -.39), (.48, -.16), (.2, -.12), (-.1, -.18), (-.48, -.13)], 'blue', .042); poly(s, [(-.26, -.14), (.28, -.14), (.20, -.26), (-.18, -.26)], 'wood', .048); s.box((0, .06, .046), (.018, .42, .006), 'dark'); poly(s, [(.02, .26), (.02, -.08), (.24, -.08)], 'white', .05); poly(s, [(-.02, .22), (-.02, -.08), (-.18, -.08)], 'cream', .05); dab(s, .34, .24, .07, .07, 'amber', .045)
        with at('tall'):           # a life ring
            s.ringtube((0, .10, .07), .28, .07, 'white', n=16, k=6); [s.tube([(.28 * math.cos(a - .18), .10 + .28 * math.sin(a - .18), .07), (.29 * math.cos(a), .10 + .29 * math.sin(a), .07), (.28 * math.cos(a + .18), .10 + .28 * math.sin(a + .18), .07)], .08, 'red', n=6) for a in np.linspace(.78, TAU + .78, 5)[:-1]]; s.tube([(-.30, .10, .13), (-.2, -.42, .10), (.15, -.38, .10), (.30, .10, .13)], .014, 'rope', n=4)
        with at('desk'):           # the one that didn't get away
            s.slab([(-.62, 0), (-.5, .20), (.5, .20), (.62, 0), (.5, -.20), (-.5, -.20)], .05, 'timb', c=(0, 0, .03)); s.blob((-.04, 0, .11), (.38, .13, .06), 'teal', n=11, k=5); s.slab([(0, 0), (.20, .16), (.14, 0), (.20, -.16)], .03, 'teal', c=(.30, 0, .10)); s.slab([(-.1, 0), (.1, .14), (.14, 0)], .02, 'sky', c=(-.02, .10, .10)); ball(s, (-.28, .03, .165), .022, 'ink', 5, 3)
        with at('side'):           # a board of knots
            frame(s, .58, .78, 'wood', 'timbt'); [s.tube(bend([(-.20, y, .06), (-.05, y + .10, .07), (.08, y - .08, .07), (0, y + .04, .09), (.20, y, .06)], 9), .022, m, n=5) for y, m in ((.22, 'white'), (0, 'rope'), (-.22, 'red'))]
        with at('door'):           # oilskins
            s.box((0, .34, .03), (.6, .10, .05), 'timb'); s.tube([(0, .36, .08), (0, .20, .13), (0, -.12, .13), (0, -.48, .12)], [.07, .20, .24, .30], 'amber', n=8, flat=(1, .45)); s.rings([s.ring((0, y, .13), a, a * .7, 9) for y, a in ((.34, .22), (.37, .20), (.46, .10), (.48, .03))], 'amber', crease=50)
        with at('wide'):           # net, floats, a starfish
            P = lambda k, j: (-1.25 + .25 * k, .18 - .16 * j - .10 * math.sin(math.pi * k / 10), .05); [s.tube([P(k, j) for k in range(11)], .008, 'rope', n=3) for j in range(3)]; [s.tube([P(k, 0), P(k, 1), P(k, 2)], .008, 'rope', n=3) for k in range(0, 11)]; [ball(s, np.array(P(k, 1)) + [0, 0, .06], .07, m, 7, 5) for k, m in ((2, 'sky'), (6, 'lime'), (9, 'coral'))]; s.slab(star5(.11, 5, .5), .03, 'coral', c=(.12, .05, .09), rot=(0, 0, 14))
    elif i == 3:
        with at('portrait'):       # a constellation
            frame(s, .90, 1.06, 'navy'); S = [(-.26, .30), (-.10, .12), (.10, .16), (.26, -.02), (.08, -.22), (-.18, -.30), (-.10, .12)]; [s.tube([(*a, .046), (*b, .046)], .007, 'gold', n=3) for a, b in zip(S, S[1:])]; [star(s, (*p, .05), .07 + .02 * (k % 2), 'glow', .01) for k, p in enumerate(S[:-1])]; dab(s, .28, .34, .09, .09, 'cream', .045); dab(s, .32, .36, .08, .08, 'navy', .048)
        with at('tall'):           # the moon's month
            [(s.ringtube((0, .50 - .25 * k, .04), .10, .012, 'gold', n=11, k=3), dab(s, 0, .50 - .25 * k, .095, .095, 'navy', .035, 11), dab(s, (-.07, -.03, 0, .03, .07)[k], .50 - .25 * k, (.02, .06, .095, .06, .02)[k], .09, 'cream', .045)) for k in range(5)]
        with at('desk'):
            s.slab([(1.5 * x, 1.5 * y) for x, y in crescent(.26, .30, 13)], .04, 'gold', c=(-.36, 0, .04), rot=(0, 0, 0)); [star(s, (x, y, .04), r, m, .03, (0, 0, a)) for x, y, r, a, m in ((.02, .12, .13, 0, 'gold'), (.32, -.06, .09, 20, 'glow'), (.52, .16, .11, 40, 'gold'), (.16, -.18, .07, 0, 'glow'))]
        with at('side'):           # a sun with a face
            [s.spike((.20 * math.cos(a), .20 * math.sin(a), .05), ((.40 if k % 2 else .32) * math.cos(a), (.40 if k % 2 else .32) * math.sin(a), .04), .055, 'gold', n=4, steps=1) for k, a in enumerate(np.linspace(0, TAU, 13)[:-1])]; s.blob((0, 0, .05), (.22, .22, .05), 'amber', n=11, k=4); [ball(s, (q * .07, .05, .095), .022, 'ink', 5, 3) for q in (-1, 1)]; s.tube(bend([(-.08, -.05, .09), (0, -.10, .10), (.08, -.05, .09)], 4), .010, 'ink', n=3)
        with at('door'):           # a starry cloak
            s.box((0, .38, .04), (.18, .08, .06), 'gold', bevel=.01); s.tube([(0, .36, .10), (0, .20, .12), (0, -.2, .12), (0, -.62, .11)], [.05, .16, .24, .30], 'wnavy', n=9, flat=(1, .42)); [star(s, (x, y, .20), .05, 'gold', .01) for x, y in ((-.08, .02), (.10, -.14), (-.10, -.34), (.06, -.46))]
        with at('wide'):
            s.tube([(-1.3 + .26 * k, .16 - .08 * math.sin(math.pi * k / 10), .04) for k in range(11)], .008, 'gold', n=3); [(s.tube([(x, .10, .045), (x, .02 - .05 * (k % 3), .045)], .005, 'gold', n=3), star(s, (x, -.08 - .05 * (k % 3), .05), .09, ('gold', 'glow')[k % 2], .02)) for k, x in enumerate(np.linspace(-1.1, 1.1, 8))]
    elif i == 4:
        with at('portrait'):       # a shield and crossed hammers
            [(s.tube([(-q * .40, -.44, .06), (q * .36, .44, .06)], .022, 'wood', n=5), s.box((q * .38, .46, .06), (.24, .14, .10), 'iron', rot=(0, 0, -q * 40), bevel=.02)) for q in (-1, 1)]; s.slab([(-.30, .30), (0, .38), (.30, .30), (.30, -.04), (.18, -.28), (0, -.42), (-.18, -.28), (-.30, -.04)], .08, 'red', c=(0, 0, .10)); s.tube([(x, y, .13) for x, y in ((-.30, .30), (0, .38), (.30, .30), (.30, -.04), (.18, -.28), (0, -.42), (-.18, -.28), (-.30, -.04), (-.30, .30))], .03, 'gold', n=4); s.slab([(0, -.20), (.13, -.10), (.15, .03), (.06, .08), (.08, .18), (0, .26), (-.04, .13), (-.14, .05), (-.14, -.08)], .03, 'gold', c=(0, 0, .15))
        with at('tall'):           # a row of horseshoes
            [s.tube(bend([(-.12, y - .10, .05), (-.15, y + .06, .05), (0, y + .16, .05), (.15, y + .06, .05), (.12, y - .10, .05)], 8), .028, m, n=5) for y, m in ((.36, 'iron'), (0, 'copper'), (-.36, 'steel'))]
        with at('desk'):           # a dragon worked in iron
            s.tube(bend([(-.62, -.10, .05), (-.40, .14, .05), (-.12, -.06, .06), (.16, .12, .06), (.42, .0, .07), (.60, .16, .08)], 12), [(0, .012), (.3, .05), (.7, .06), (1, .045)], 'iron', n=6); s.blob((.66, .18, .08), (.11, .06, .05), 'iron', n=7, k=4); s.slab([(0, 0), (-.10, .26), (.10, .20), (.16, .28), (.24, .14), (.20, 0)], .02, 'red', c=(-.06, .04, .05)); ball(s, (.68, .20, .125), .014, 'glow', 4, 3); s.tube(bend([(.76, .17, .08), (.86, .20, .08), (.98, .14, .08)], 3), [.02, .035, .03, .002], 'ember', n=5)
        with at('side'):
            s.tube([(0, .02, .08), (0, -.40, .10)], [.05, .035], 'iron', n=6); s.ringtube((0, .06, .12), .11, .02, 'iron', n=10, k=4, rot=(90, 0, 0)); s.blob((0, .10, .12), (.09, .06, .09), 'ember', n=7, k=3); s.tube(bend([(0, .10, .12), (.02, .26, .12), (0, .46, .12)], 4), [.08, .085, .06, .03, .002], 'glow', n=6); s.box((0, -.12, .03), (.14, .34, .05), 'iron', bevel=.01)
        with at('door'):           # a leather apron and gauntlets
            s.box((0, .36, .03), (.56, .08, .05), 'iron'); s.slab([(-.12, .30), (.12, .30), (.14, .06), (.26, -.02), (.28, -.56), (-.28, -.56), (-.26, -.02), (-.14, .06)], .03, 'leather', c=(0, 0, .07)); s.box((0, -.24, .095), (.26, .16, .02), 'wood', bevel=.01); [s.tube([(-.08 * q, .30, .07), (0, .38, .06)], .010, 'dark', n=3) for q in (-1, 1)]
        with at('wide'):
            [s.ringtube((-1.2 + .15 * k, .14 - .16 * math.sin(math.pi * k / 16), .06), .07, .018, 'iron', n=7, k=3, rot=(90 * (k % 2), 0, 0)) for k in range(17)]; [s.slab([(-.10, .10), (.10, .10), (.10, -.02), (0, -.14), (-.10, -.02)], .03, m, c=(x, -.12, .06)) for x, m in ((-.7, 'gold'), (0, 'red'), (.7, 'gold'))]
    elif i == 5:
        with at('portrait'):       # snow mountains at dusk
            frame(s, 1.0, .82, 'wpink' if False else 'pink', 'ice', .05); poly(s, [(-.48, -.39), (.48, -.39), (.48, -.06), (.30, .12), (.14, -.02), (-.10, .26), (-.34, -.04), (-.48, .06)], 'blue', .042); [poly(s, P, 'snow', .046) for P in ([(-.10, .26), (.0, .14), (-.06, .16), (-.12, .08), (-.20, .14)], [(.30, .12), (.38, .04), (.30, .05), (.23, .05)], [(-.48, -.39), (.48, -.39), (.48, -.22), (.1, -.16), (-.2, -.24), (-.48, -.18)])]; [poly(s, [(x - .06, -.28), (x + .06, -.28), (x, -.06)], 'green', .05) for x in (-.32, -.18, .34)]
        with at('tall'):           # snowshoes, crossed
            [(s.tube([(q * .24 + .14 * math.cos(a) * .9, .30 * math.sin(a) + .06, .05 + .02 * q) for a in np.linspace(0, TAU, 13)], .018, 'cut', n=4), [s.tube([(q * .24 - .12, y, .05), (q * .24 + .12, y, .05)], .008, 'rope', n=3) for y in (-.12, .04, .20)], s.tube([(q * .24, -.24, .05), (q * .24, -.46, .05)], .018, 'cut', n=4)) for q in (-1, 1)]
        with at('desk'):           # antlers of ice
            s.slab([(-.12, .10), (.12, .10), (.10, -.12), (0, -.20), (-.10, -.12)], .05, 'timb', c=(0, -.02, .03)); [(s.tube(bend([(q * .05, .04, .08), (q * .34, .06, .16), (q * .52, .30, .12)], 4), [.045, .04, .034, .026, .010], 'ice', n=5), [s.spike((q * x, y, .14), (q * (x + .02), y + h_, .16), .028, 'ice', n=4, steps=1) for x, y, h_ in ((.20, .05, .22), (.36, .09, .26), (.46, .18, .18))]) for q in (-1, 1)]
        with at('side'):           # a wreath of fir with a bow
            [clump(s, (.28 * math.cos(a), .28 * math.sin(a), .05), .13, n=5, b=2) for a in np.linspace(0, TAU, 10)[:-1]]; [ball(s, (.28 * math.cos(a), .28 * math.sin(a), .12), .03, 'red', 5, 3) for a in np.linspace(.35, TAU + .35, 7)[:-1]]; [s.blob((q * .09, -.28, .13), (.09, .06, .03), 'red', n=7, k=3) for q in (-1, 1)]
        with at('door'):           # a coat and mittens on a string
            s.box((0, .36, .03), (.6, .08, .05), 'ice', bevel=.01); s.tube([(0, .34, .10), (0, .18, .13), (0, -.12, .13), (0, -.40, .12)], [.08, .20, .23, .28], 'wsky', n=8, flat=(1, .5)); s.belt((0, -.42, .12), .29, .15, .08, .04, 'white', n=10); s.belt((0, .30, .12), .12, .09, .07, .04, 'white', n=9); [s.blob((q * .34, -.18, .10), (.06, .09, .04), 'red', n=7, k=4) for q in (-1, 1)]; s.tube([(-.34, -.10, .10), (-.16, .30, .16), (.16, .30, .16), (.34, -.10, .10)], .008, 'white', n=3)
        with at('wide'):
            [s.spike((x, .20, .06), (x, .20 - h_, .06), .035, 'ice', n=4, steps=1) for x, h_ in zip(np.linspace(-1.2, 1.2, 15), (.2, .34, .16, .26, .40, .18, .3, .22, .36, .2, .28, .42, .16, .3, .22))]; s.blob((0, .22, .06), (1.3, .06, .06), 'snow', n=14, k=3)
    elif i == 6:
        with at('portrait'):       # great-grandfather, a bat in a collar
            s.ringtube((0, 0, .05), .46, .06, 'gold', n=18, k=5, sy=1.2); dab(s, 0, 0, .44, .54, 'velvet', .035, 16); dab(s, 0, -.28, .28, .22, 'char', .042); dab(s, 0, .06, .16, .18, 'plum', .046); [poly(s, [(q * .05, .18), (q * .20, .40), (q * .16, .12)], 'plum', .045) for q in (-1, 1)]; [dab(s, q * .06, .08, .032, .040, 'glow', .052) for q in (-1, 1)]; [poly(s, [(q * .02, -.10), (q * .30, -.02), (q * .20, -.26)], 'red', .050) for q in (-1, 1)]; [poly(s, [(q * .02, -.02), (q * .05, -.02), (q * .035, -.08)], 'white', .053) for q in (-1, 1)]
        with at('tall'):           # a mirror that shows nothing
            P = arch_pts(0, .50, -.50, 1.05, 'point', 7); poly(s, P, 'night', .03); s.tube([(x, y, .05) for x, y in P + [P[0]]], .045, 'timbt', n=5); [s.box((.06, .10, .035), (.02, .5, .004), 'plum', rot=(0, 0, -14))]; s.spike((0, .55, .05), (0, .76, .05), .05, 'gold', n=4, steps=1)
        with at('desk'):           # a flight of bats
            for x, y, a, r in ((-.52, .10, 8, 1.0), (-.12, -.06, -6, 1.25), (.32, .12, 10, .9), (.60, -.10, -12, .75)):
                with s.at((x, y, .05), (0, 0, a), r):
                    s.slab([(0, -.06), (.05, -.02), (.12, -.06), (.17, 0), (.26, -.02), (.22, .12), (.07, .07), (.04, .13), (0, .09), (-.04, .13), (-.07, .07), (-.22, .12), (-.26, -.02), (-.17, 0), (-.12, -.06), (-.05, -.02)], .03, 'char'); [ball(s, (q * .018, .06, .02), .010, 'glow', 4, 3) for q in (-1, 1)]
        with at('side'):           # a mask
            s.blob((0, 0, .06), (.20, .27, .07), 'bone', n=10, k=5); [s.blob((q * .08, .05, .115), (.055, .035, .02), 'ink', n=7, k=3, rot=(0, 0, q * 16)) for q in (-1, 1)]; s.tube(bend([(-.09, -.12, .11), (0, -.16, .12), (.09, -.12, .11)], 4), .012, 'red', n=3); [s.spike((q * .10, .20, .05), (q * .20, .50, .04), .055, 'plum', n=5, steps=2) for q in (-1, 1)]; s.gem((0, .20, .11), .04, .10, 'glow', n=5)
        with at('door'):           # an opera cloak
            s.box((0, .38, .04), (.20, .08, .06), 'gold', bevel=.01); s.tube([(0, .36, .10), (0, .20, .12), (0, -.2, .12), (0, -.64, .11)], [.06, .17, .24, .31], 'velvet', n=9, flat=(1, .42)); s.slab([(-.20, .40), (-.05, .24), (0, .30), (.05, .24), (.20, .40), (.12, .16), (0, .20), (-.12, .16)], .03, 'red', c=(0, 0, .20))
        with at('wide'):           # a spider's bunting
            s.tube([(-1.3 + .26 * k, .18 - .10 * math.sin(math.pi * k / 10), .05) for k in range(11)], .008, 'white', n=3); [s.slab([(-.13, 0), (.13, 0), (.09, -.10), (0, -.26), (-.09, -.10)], .02, ('velvet', 'char')[k % 2], c=(-1.05 + .30 * k, .10 - .08 * math.sin(math.pi * k / 7), .06)) for k in range(8)]; s.tube([(.9, .12, .06), (.9, -.24, .08)], .004, 'white', n=3); ball(s, (.9, -.28, .08), .045, 'char', 6, 4); [s.tube([(.9, -.28, .08), (.9 + q * .08, -.24 + .03 * k, .10), (.9 + q * .11, -.32 + .04 * k, .08)], .005, 'char', n=3) for q in (-1, 1) for k in (-1, 0, 1)]
    else:
        with at('portrait'):       # the plans for a flying machine
            frame(s, 1.0, .86, 'blue', 'copper'); [s.tube([(*a, .045), (*b, .045)], .006, 'white', n=3) for a, b in (((-.36, 0), (.36, 0)), ((-.30, .10), (.30, .10)), ((-.1, -.2), (.1, -.2)), ((-.36, 0), (-.1, -.2)), ((.36, 0), (.1, -.2)))]; s.ringtube((0, .10, .045), .14, .006, 'white', n=12, k=3); s.ringtube((-.30, .24, .045), .09, .005, 'white', n=9, k=3); s.ringtube((.30, .24, .045), .09, .005, 'white', n=9, k=3); [s.box((-.34 + .02 * k, -.34 + .05 * k, .045), (.14, .012, .004), 'white') for k in range(3)]
        with at('tall'):           # three clocks that disagree
            for k, (y, m) in enumerate(((.40, 'brass'), (.02, 'copper'), (-.36, 'steel'))):
                s.ringtube((0, y, .05), .16, .03, m, n=14, k=5); dab(s, 0, y, .155, .155, 'white', .045, 14); s.box((.03 * (-1) ** k, y + .04, .052), (.016, .10, .006), 'ink', rot=(0, 0, 25 - 60 * k)); s.box((.02, y - .02 * (k - 1), .054), (.10, .012, .006), 'red', rot=(0, 0, 70 * k)); [s.box((.125 * math.cos(a), y + .125 * math.sin(a), .05), (.03, .010, .004), 'ink', rot=(0, 0, math.degrees(a))) for a in np.linspace(0, TAU, 9)[:-1]]
        with at('desk'):
            [gear(s, (x, y, .05), r, m, n) for x, y, r, m, n in ((-.50, 0, .24, 'brass', 12), (-.15, .12, .16, 'copper', 9), (.14, -.02, .20, 'steel', 11), (.48, .08, .22, 'brass', 11), (.76, -.08, .13, 'copper', 8))]
        with at('side'):           # a speaking tube and a lever
            s.box((0, 0, .03), (.42, .62, .05), 'copper', bevel=.02); s.tube(bend([(-.10, -.30, .08), (-.12, .0, .10), (-.10, .16, .16)], 4), .035, 'brass', n=6); s.tube([(-.10, .16, .16), (-.10, .20, .26)], [.04, .11], 'brass', n=9, cap1='ink'); s.tube([(.10, -.10, .06), (.12, .14, .22)], .018, 'steel', n=5); ball(s, (.12, .16, .23), .045, 'red', 7, 4); [ball(s, (a, b, .06), .02, 'gold', 4, 3) for a in (-.18, .18) for b in (-.27, .27)]
        with at('door'):           # goggles and overalls
            s.box((0, .36, .03), (.6, .08, .05), 'brass', bevel=.01); s.slab([(-.16, .28), (-.10, .28), (-.10, .06), (.10, .06), (.10, .28), (.16, .28), (.20, -.10), (.24, -.60), (.03, -.60), (0, -.20), (-.03, -.60), (-.24, -.60), (-.20, -.10)], .05, 'blue', c=(0, 0, .07)); s.box((0, -.02, .10), (.18, .14, .02), 'sky', bevel=.01); [(s.ringtube((q * .08, .40, .12), .065, .018, 'brass', n=10, k=4), dab(s, q * .08, .40, .06, .06, 'sky', .12, 9)) for q in (-1, 1)]
        with at('wide'):           # a pipe with gauges and bulbs
            s.tube([(-1.3, .12, .08), (1.3, .12, .08)], .045, 'copper', n=6); [s.belt((x, .12, .08), .06, .06, .05, .015, 'brass', n=6) if False else ball(s, (x, .12, .08), .07, 'brass', 7, 4) for x in (-1.2, -.4, .4, 1.2)]; [(s.tube([(x, .10, .10), (x, 0, .10)], .03, 'brass', n=5), ball(s, (x, -.06, .10), (.055, .07, .055), 'glow', 7, 4)) for x in (-.8, 0, .8)]


# ------------------------------------------------------------------ somebody to keep you company, and something green
def _cat(s, p, m, yaw=0, k=1.0, curled=True, eye='lime'):
    with s.at(p, (0, yaw, 0), k):
        if curled:
            s.blob((0, .10, 0), (.24, .13, .20), m, n=10, k=5); s.blob((.17, .14, .10), (.10, .09, .09), m, n=8, k=5); [s.spike((.17 + q * .05, .20, .09), (.17 + q * .08, .31, .07), .035, m, n=4, steps=1) for q in (-1, 1)]; s.tube(bend([(-.20, .08, .04), (-.16, .08, .22), (.10, .07, .24)], 5), .035, m, n=5); [s.box((.17 + q * .035, .15, .185), (.035, .008, .006), 'ink') for q in (-1, 1)]
        else:
            s.tube([(0, 0, 0), (0, .14, 0), (0, .30, .02), (0, .38, .03)], [.13, .15, .10, .07], m, n=9); s.blob((0, .46, .05), (.10, .09, .09), m, n=8, k=5); [s.spike((q * .05, .52, .04), (q * .08, .63, .02), .035, m, n=4, steps=1) for q in (-1, 1)]; [ball(s, (q * .04, .47, .13), .018, eye, 5, 3) for q in (-1, 1)]; [s.blob((q * .06, .02, .13), (.035, .03, .05), m, n=5, k=3) for q in (-1, 1)]; s.tube(bend([(.06, .04, -.12), (.26, .05, -.06), (.24, .10, .12), (.14, .06, .2)], 6), .03, m, n=5)


@prop(F, 128, n=8, ground=None)
def DormPet(s, i):
    """A companion in the corner by the mirror and plants by the door and the step: 0 an owl on its perch, 1 a hedgehog and a rabbit in a basket, 2 an octopus in a tank, 3 a cat with stars in its coat, 4 a baby dragon on coals, 5 two penguins, 6 a black cat and a plant that bites, 7 a clockwork dog."""
    dmats(s); A, B, E = (4.42, 0, .84), (-4.72, 0, 5.02), (4.62, 0, 4.86); POT = ('padd', 'barky', 'sky', 'navy', 'iron', 'ice', 'timbd', 'copper')[i]
    for (x, y, z), k in ((B, 0), (E, 1)):
        with s.at((x, y, z), (0, 40 * k, 0)):
            s.tube([(0, 0, 0), (0, .06, 0), (0, .34, 0), (0, .38, 0)], [.16, .20, .25, .22], POT, n=9, cap1='dark'); h_ = .95 + .30 * k
            if i in (0, 1): [s.tube(bend([(0, .36, 0), (.10 * math.cos(a), .36 + h_ * .7, .10 * math.sin(a)), (.42 * math.cos(a), .36 + h_ * (.55 + .2 * (j % 2)), .42 * math.sin(a))], 5), [.018, .06, .07, .055, .03, .004], ('green', 'lime')[j % 2], n=4, flat=(1, .2)) for j, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; i == 1 and [flower(s, (.12 * math.cos(a), .4, .12 * math.sin(a)), .5, .09, 1) for a in (1, 3, 5)]
            elif i == 2: [s.tube(bend([(.06 * math.cos(a), .36, .06 * math.sin(a)), (.16 * math.cos(a + .6), .36 + h_ * .5, .16 * math.sin(a + .6)), (.10 * math.cos(a), .36 + h_ * (.8 + .2 * (j % 2)), .10 * math.sin(a))], 7), [.03, .045, .05, .05, .05, .045, .03, .004], ('teal', 'green', 'coral')[j % 3], n=4, flat=(1, .3)) for j, a in enumerate(np.linspace(0, TAU, 7)[:-1])]
            elif i == 3: s.tube(bend([(0, .36, 0), (.05, .8, 0), (-.03, .36 + h_, .03)], 5), .025, 'teal', n=5); [s.tube(bend([(0, y0, 0), (.16 * math.cos(a), y0 + .14, .16 * math.sin(a)), (.32 * math.cos(a), y0 + .06, .32 * math.sin(a))], 4), [.015, .05, .06, .04, .004], 'teal', n=4, flat=(1, .25)) for a, y0 in ((0, .5), (2.2, .6), (4.3, .72), (1.2, .85))]; star(s, (-.03, .42 + h_, .05), .18, 'glow', .05, (-30, 0, 10)); star(s, (.20, .20 + h_, .1), .10, 'glow', .04, (-20, 40, 0))
            elif i == 4: [s.tube(bend([(.05 * math.cos(a), .36, .05 * math.sin(a)), (.18 * math.cos(a), .36 + h_ * .5, .18 * math.sin(a)), (.12 * math.cos(a), .36 + h_ * (.7 + .3 * (j % 2)), .12 * math.sin(a))], 5), [.05, .08, .08, .06, .035, .002], ('ember', 'red', 'amber')[j % 3], n=5) for j, a in enumerate(np.linspace(0, TAU, 7)[:-1])]
            elif i == 5: [s.rings([s.ring((0, y0, 0), a, a, 9) for y0, a in ((q, .36 - .07 * j), (q + .06, .34 - .07 * j), (q + .34, .05))], 'green', crease=30) for j, q in enumerate(np.arange(.42, .42 + h_ * .8, .26)) if .36 - .07 * j > .08]; [s.rings([s.ring((0, y0, 0), a, a, 9) for y0, a in ((q + .06, .24 - .05 * j), (q + .30, .06))], 'snow', crease=30) for j, q in enumerate(np.arange(.42, .42 + h_ * .8, .26)) if .24 - .05 * j > .04]; ball(s, (0, .46 + h_, 0), .05, 'glow')
            elif i == 6:
                for a, h2 in ((.4, .95), (2.6, .70), (4.6, .82)) if k else ((1.0, .85), (3.6, .6)):
                    p = vec(.24 * math.cos(a), .36 + h2, .24 * math.sin(a)); s.tube(bend([(0, .36, 0), (.05 * math.cos(a), .36 + h2 * .6, .05 * math.sin(a)), p], 5), .025, 'green', n=5)
                    with s.at(p, (0, 90 - math.degrees(a), 0)):
                        [s.blob((0, q * .045, .10), (.10, .05, .14), ('plum', 'plum')[q > 0], n=8, k=4, rot=(-q * 20, 0, 0)) for q in (-1, 1)]; [s.spike((x, q * .06, .19 - abs(x) * .4), (x, q * .0, .22 - abs(x) * .4), .014, 'bone', n=4, steps=1) for x in (-.06, 0, .06) for q in (-1, 1)]
                [s.tube(bend([(0, .36, 0), (.16 * math.cos(a), .5, .16 * math.sin(a)), (.32 * math.cos(a), .42, .32 * math.sin(a))], 4), [.015, .05, .05, .03, .004], 'green', n=4, flat=(1, .25)) for a in np.linspace(0, TAU, 6)[:-1]]
            else: s.tube([(0, .36, 0), (0, .36 + h_, 0)], .03, 'brass', n=6); [(s.tube([(0, y0, 0), (.24 * math.cos(a), y0 + .10, .24 * math.sin(a))], .014, 'brass', n=4), s.slab([(0, -.10), (.08, 0), (0, .16), (-.08, 0)], .015, ('copper', 'steel')[j % 2], c=(.30 * math.cos(a), y0 + .14, .30 * math.sin(a)), rot=(-30, 90 - math.degrees(a), 0))) for j, (a, y0) in enumerate(zip(np.arange(8) * 2.4, np.linspace(.5, .3 + h_, 8)))]; gear(s, (0, .42 + h_, 0), .12, 'gold', 8)
    with s.at(A, (0, -38, 0)):
        if i == 0:
            s.tube([(0, 0, 0), (0, .04, 0), (0, .10, 0), (0, 1.15, 0)], [.24, .20, .05, .035], 'timbt', n=7); s.tube([(-.32, 1.18, 0), (.32, 1.18, 0)], .035, 'timbt', n=6); s.blob((0, 1.42, 0), (.16, .23, .14), 'wtan', n=9, k=6); s.blob((0, 1.40, .07), (.11, .17, .09), 'cream', n=8, k=5); s.blob((0, 1.70, .02), (.16, .14, .13), 'wtan', n=9, k=5); [s.blob((q * .065, 1.71, .12), (.062, .065, .03), 'cream', n=8, k=4) for q in (-1, 1)]; [ball(s, (q * .065, 1.71, .145), .034, 'amber', 7, 4) for q in (-1, 1)]; [ball(s, (q * .065, 1.71, .165), .018, 'ink', 5, 3) for q in (-1, 1)]; s.spike((0, 1.68, .14), (0, 1.61, .18), .025, 'gold', n=4, steps=1); [s.spike((q * .10, 1.80, .02), (q * .17, 1.95, -.01), .04, 'wtan', n=4, steps=1) for q in (-1, 1)]; [s.blob((q * .16, 1.40, -.02), (.05, .19, .12), 'timbd', n=7, k=5) for q in (-1, 1)]; [paw(s, (q * .06, 1.19, .05), .035, 'gold') for q in (-1, 1)]; s.box((0, .60, .06), (.36, .24, .03), 'page', rot=(-10, 0, 0))
        elif i == 1:
            s.rings([s.ring((0, y, 0), a, a * .8, 12) for y, a in ((0, .40), (.24, .50), (.28, .48), (.12, .40))], 'cut', cap1='pad', crease=30); [s.belt((0, y, 0), .42 + y * .3, .34 + y * .24, .03, .012, 'wood', n=12) for y in (.07, .17)]
            with s.at((-.14, .18, .04), (0, 20, 0)):          # rabbit
                s.blob((0, .12, 0), (.15, .14, .17), 'white', n=9, k=5); s.blob((0, .27, .10), (.10, .10, .10), 'white', n=8, k=5); [s.tube(bend([(q * .04, .35, .08), (q * .06, .50, .04), (q * .12, .58, .02)], 4), [.03, .038, .036, .028, .010], 'white', n=5) for q in (-1, 1)]; [ball(s, (q * .06, .29, .175), .016, 'ink', 5, 3) for q in (-1, 1)]; ball(s, (0, .26, .195), .014, 'pink', 4, 3)
            with s.at((.20, .18, .06), (0, -24, 0)):          # hedgehog
                s.blob((0, .10, 0), (.15, .12, .17), 'tan', n=9, k=5); r = np.random.default_rng(2); [s.spike(d * [.13, .11, .15] + [0, .10, -.02], d * [.23, .21, .25] + [0, .10, -.04], .022, 'dark', n=3, steps=1) for d in [np.array([math.sin(b) * math.cos(a), max(.1, math.cos(b)), math.sin(b) * math.sin(a) - .25]) for a, b in zip(np.arange(26) * 2.4, np.linspace(.1, 1.7, 26))]]; s.spike((0, .08, .13), (0, .06, .24), .06, 'tan', n=6, steps=1); ball(s, (0, .065, .245), .018, 'ink', 5, 3); [ball(s, (q * .04, .12, .16), .013, 'ink', 4, 3) for q in (-1, 1)]
            [(s.tube([(x, 0, z), (x, h_, z)], .035, 'white', n=6), s.rings([s.ring((x, h_ + y, z), a, a, 9) for y, a in ((-.02, .05), (-.03, .13), (.03, .14), (.10, .05))], 'coral', crease=60)) for x, z, h_ in ((.52, .20, .22), (.60, .06, .14), (-.50, .28, .17))]
        elif i == 2:
            s.box((0, .28, 0), (.92, .56, .60), 'timbd', bevel=.02); [s.box((q * .20, .30, .31), (.36, .36, .03), 'timb', bevel=.01) for q in (-1, 1)]; [s.box((q * .43, .98, e * .27), (.05, .84, .05), 'brass') for q in (-1, 1) for e in (-1, 1)]; [s.box((0, y, e * .27), (.90, .05, .05), 'brass') for y in (.58, 1.40) for e in (-1, 1)]; [s.box((q * .43, y, 0), (.05, .05, .58), 'brass') for y in (.58, 1.40) for q in (-1, 1)]; s.box((0, .63, 0), (.82, .08, .50), 'sand'); s.box((0, 1.32, 0), (.82, .02, .50), 'sky')
            s.blob((0, .98, 0), (.17, .20, .16), 'coral', n=10, k=6); [s.tube(bend([(.10 * math.cos(a), .84, .08 * math.sin(a)), (.24 * math.cos(a), .74, .16 * math.sin(a)), (.32 * math.cos(a + .3), .84 + .06 * (j % 2), .20 * math.sin(a + .3))], 5), [.05, .045, .04, .032, .024, .012], 'coral', n=5) for j, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; [ball(s, (q * .07, 1.0, .14), .045, 'white', 6, 4) for q in (-1, 1)]; [ball(s, (q * .07, 1.0, .18), .022, 'ink', 5, 3) for q in (-1, 1)]; [ball(s, (.28 - .05 * k, .90 + .12 * k, .10), .022 + .006 * k, 'white', 5, 3) for k in range(3)]; [s.tube(bend([(x, .66, -.12), (x + .05, .86, -.14), (x - .02, 1.12, -.12)], 5), .025, 'green', n=4, flat=(1, .3)) for x in (-.34, -.27, .34)]; s.slab(star5(.07, 5, .5), .02, 'amber', c=(-.2, .69, .16), rot=(80, 0, 0))
        elif i == 3:
            cushion(s, (0, .10, 0), .82, .20, .66, 'pad'); _cat(s, (0, .17, 0), 'navy', 0, 1.35); [star(s, (x, y, z), r, 'glow', .01, (a, b, 0)) for x, y, z, r, a, b in ((-.12, .45, .10, .035, -60, 0), (.04, .47, .05, .028, -80, 0), (-.22, .38, .16, .024, -40, -20), (.10, .40, .20, .022, -40, 20))]; [s.tube([(q * .30, .02, .26), (q * .42, .03, .34)], [.03, .015], 'gold', n=4) for q in (-1, 1)]; s.tube([(-.50, 0, -.3), (-.50, 1.5, -.34)], .02, 'gold', n=4); [star(s, (-.50 + .12 * math.sin(k * 2), 1.45 - .24 * k, -.30), .09, 'glow', .03, (0, 20 * k, 0)) for k in range(3)]
        elif i == 4:
            s.rings([s.ring((0, y, 0), a, a, 11) for y, a in ((0, .30), (.08, .42), (.24, .50), (.28, .46))], 'iron', crease=30, cap1='ember'); r = np.random.default_rng(6); [s.blob((.34 * math.cos(a), .28, .34 * math.sin(a)), (.09, .06, .08), ('coal', 'ember')[k % 2], n=5, k=3) for k, a in enumerate(np.linspace(0, TAU, 10)[:-1])]
            with s.at((0, .28, 0), (0, 0, 0)):
                s.tube(bend([(-.30, .06, -.10), (-.20, .08, .16), (.10, .12, .10), (.06, .24, .02), (.10, .40, .10)], 10), [(0, .01), (.25, .06), (.55, .12), (.8, .09), (1, .06)], 'red', n=8); s.blob((.11, .46, .14), (.09, .08, .11), 'red', n=8, k=5); s.blob((.12, .43, .24), (.05, .04, .06), 'red', n=7, k=4); [s.spike((.11 + q * .05, .52, .10), (.11 + q * .10, .66, .02), .025, 'gold', n=4, steps=2) for q in (-1, 1)]; [ball(s, (.11 + q * .055, .485, .205), .022, 'glow', 5, 3) for q in (-1, 1)]; [s.slab([(0, 0), (q * .18, .26), (q * .30, .20), (q * .26, .06), (q * .14, -.02)], .02, 'amber', c=(.05 + q * .06, .24, -.02), rot=(-20, q * -20, 0)) for q in (-1, 1)]; [s.spike((-.10 + .06 * k, .20 + .02 * k, .10), (-.12 + .06 * k, .29 + .02 * k, .08), .02, 'gold', n=4, steps=1) for k in range(4)]; [s.tube([(.13, .44, .30), (.14, .46, .38), (.15, .52, .46)], [.012, .035, .002], 'flame', n=5)]
        elif i == 5:
            s.rings([s.ring((0, y, 0), a, a * .8, 12) for y, a in ((0, .62), (.06, .62), (.10, .54))], 'ice', crease=30, cap1='snow')
            for x, z, a, k in ((-.16, 0, 14, 1.0), (.24, .08, -20, .72)):
                with s.at((x, .10, z), (0, a, 0), k):
                    s.blob((0, .26, 0), (.18, .28, .16), 'char', n=10, k=6); s.blob((0, .24, .05), (.14, .24, .13), 'white', n=9, k=6); s.blob((0, .58, .01), (.13, .12, .12), 'char', n=9, k=5); [s.blob((q * .055, .58, .08), (.055, .06, .05), 'white', n=7, k=4) for q in (-1, 1)]; [ball(s, (q * .05, .60, .13), .016, 'ink', 5, 3) for q in (-1, 1)]; s.spike((0, .56, .12), (0, .54, .20), .03, 'amber', n=5, steps=1); [s.blob((q * .18, .28, 0), (.03, .17, .08), 'char', n=6, k=4, rot=(0, 0, q * 14)) for q in (-1, 1)]; [s.blob((q * .07, .01, .08), (.055, .02, .08), 'amber', n=6, k=3) for q in (-1, 1)]; s.belt((0, .46, 0), .135, .125, .06, .03, ('red', 'blue')[k < 1], n=10)
        elif i == 6:
            s.tube([(0, 0, 0), (0, .60, 0)], [.13, .10], 'timbd', n=8); s.rings([s.ring((0, y, 0), .32, .32, 12) for y in (.60, .66)], 'timbd', crease=20); cushion(s, (0, .70, 0), .56, .10, .50, 'pad'); _cat(s, (0, .74, 0), 'char', 0, 1.15, False, 'glow'); s.belt((0, 1.17, .03), .08, .08, .03, .012, 'red', n=9); ball(s, (0, 1.15, .115), .022, 'gold', 5, 3)
        else:
            with s.at((0, 0, 0), (0, 0, 0)):
                s.tube([(0, .42, -.26), (0, .44, 0), (0, .46, .22)], [.15, .17, .15], 'copper', n=9); [s.belt((0, .44, z), .172, .172, .04, .014, 'brass', n=9) if False else s.ringtube((0, .44, z), .165, .018, 'brass', n=10, k=4) for z in (-.16, .10)]; [(s.tube([(q * .10, .36, e * .20), (q * .11, .18, e * .22), (q * .10, .04, e * .20)], [.045, .03, .03], 'brass', n=5), s.blob((q * .10, .03, e * .20 + .03), (.05, .035, .07), 'iron', n=6, k=3), ball(s, (q * .11, .20, e * .22), .04, 'steel', 6, 4)) for q in (-1, 1) for e in (-1, 1)]; s.box((0, .66, .34), (.22, .20, .22), 'copper', bevel=.03); s.box((0, .62, .50), (.12, .11, .14), 'brass', bevel=.02); s.box((0, .655, .575), (.05, .035, .02), 'ink', bevel=.005); [(s.ringtube((q * .06, .70, .455), .035, .010, 'gold', n=8, k=3), ball(s, (q * .06, .70, .45), .028, 'glow', 6, 4)) for q in (-1, 1)]; [s.slab([(0, 0), (.08, .02), (.09, -.13), (.02, -.15)], .02, 'brass', c=(q * .11, .75, .32), rot=(0, 90 * q, -10 * q)) for q in (-1, 1)]; s.tube([(0, .50, -.38), (0, .62, -.50), (0, .74, -.46)], .02, 'steel', n=4); ball(s, (0, .76, -.45), .035, 'red'); gear(s, (.18, .46, 0), .10, 'steel', 8, .03, (0, 90, 0)); s.tube([(-.18, .48, 0), (-.30, .48, 0)], .018, 'gold', n=4); s.slab([(-.09, .05), (0, .02), (.09, .05), (.09, -.05), (0, -.02), (-.09, -.05)], .02, 'gold', c=(-.31, .48, 0), rot=(0, 90, 0)); s.tube([(.34, .03, .42), (.46, .03, .50)], .03, 'steel', n=5) if False else None


# ------------------------------------------------------------------ underfoot, and at the window
@prop(F, 128, n=8, ground=None)
def DormRug(s, i):
    """A rug before the hearth and a small one by the bed: 0 the sun and moon, 1 a leaf, 2 a scallop shell, 3 a star, 4 flames, 5 a white fur, 6 a bat, 7 a cog. Slot Fabric."""
    dmats(s)
    big = {0: [(1.75 * math.cos(a), 1.45 * math.sin(a)) for a in np.linspace(0, TAU, 21)[:-1]], 1: [(1.9 * math.sin(t) * .62 * math.sin(t * .5 + .25) if False else x, z) for x, z in ((0, -1.75), (.55, -1.35), (.95, -.75), (1.12, -.1), (1.0, .6), (.62, 1.2), (0, 1.75), (-.62, 1.2), (-1.0, .6), (-1.12, -.1), (-.95, -.75), (-.55, -1.35))],
           2: [(1.7 * math.sin(a) * (1 + .05 * math.cos(9 * a)), 1.55 * -math.cos(a) * (1 + .05 * math.cos(9 * a)) + .15) for a in np.linspace(-2.5, 2.5, 21)] + [(.5, 1.62), (-.5, 1.62)], 3: [(1.1 * x, 1.1 * y) for x, y in star5(1.75, 5, .55)], 4: [(1.55 * math.cos(a) * (1.14 if k % 2 else .92), 1.55 * math.sin(a) * (1.14 if k % 2 else .92)) for k, a in enumerate(np.linspace(0, TAU, 25)[:-1])],
           5: [((1.45 + .18 * math.sin(5 * a) + .12 * math.cos(3 * a)) * math.cos(a) * 1.12, (1.45 + .18 * math.sin(5 * a) + .12 * math.cos(3 * a)) * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], 6: [(7.4 * x, 7.0 * (y - .02)) for x, y in ((0, -.10), (.05, -.02), (.14, -.08), (.18, .0), (.25, -.04), (.23, .13), (.09, .09), (.05, .19), (0, .13), (-.05, .19), (-.09, .09), (-.23, .13), (-.25, -.04), (-.18, .0), (-.14, -.08), (-.05, -.02))],
           7: [(r * math.cos(a), r * math.sin(a)) for k in range(14) for r, a in ((1.34, TAU * (k - .25) / 14), (1.62, TAU * (k - .15) / 14), (1.62, TAU * (k + .15) / 14), (1.34, TAU * (k + .25) / 14))]}[i]
    import bpy  # noqa: F401 (mathutils comes with it)
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector

    def lay(P, y, m, k=1.0, at=(1.65, 2.9), turn=0.0):
        c, d = math.cos(turn), math.sin(turn); Q = [((x * c - z * d) * k, (x * d + z * c) * k) for x, z in P]; V = [(at[0] + x, y, at[1] + z) for x, z in Q]
        for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in Q]]):
            quadz(s, [V[j] for j in t], m, (0, 1, 0))
    t = {1: math.pi / 2, 2: 0, 3: math.pi / 2 * 0, 6: 0}.get(i, 0); ed, mid, inn = (('gold', 'cloth', 'navy'), ('lime', 'cloth', 'green'), ('coral', 'cloth', 'cream'), ('gold', 'cloth', 'navy'), ('amber', 'cloth', 'red'), ('snow', 'white', 'cloth'), ('red', 'cloth', 'char'), ('brass', 'cloth', 'copper'))[i]
    lay(big, .012, ed, 1.0, turn=t); lay(big, .018, mid, .92 if i not in (3, 6) else .88, turn=t)
    if i in (0, 3, 4, 7): lay([(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], .024, inn, .70); lay([(x, y) for x, y in (star5(.62, 8 if i != 3 else 5, .6))], .030, ed)
    if i == 1: [lay([(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)] if False else [(0, -.04), (.62, .30 * 1), (.66, .36), (0, .04)], .024, inn, 1.0, (1.65 + .0, 2.9) if False else (1.65 + (-1.2 + .55 * k) * -1, 2.9), math.pi / 2 * q + (.0 if q > 0 else math.pi * 0)) for k in range(5) for q in (-1, 1)] if False else [quadz(s, [(1.65 + x, .024, 2.9), (1.65 + x + .10, .024, 2.9), (1.65 + x - .32, .024, 2.9 + q * w), (1.65 + x - .38, .024, 2.9 + q * w)], inn, (0, 1, 0)) for x, w in ((-.9, .45), (-.4, .72), (.1, .82), (.6, .70), (1.1, .42)) for q in (-1, 1)]; i == 1 and quadz(s, [(-.05, .026, 2.86), (3.3, .026, 2.88), (3.3, .026, 2.92), (-.05, .026, 2.94)], inn, (0, 1, 0))
    if i == 2: [quadz(s, [(1.65 + .10 * math.sin(a) - .02, .024, 4.3), (1.65 + .10 * math.sin(a) + .02, .024, 4.3), (1.65 + 1.38 * math.sin(a) + .05, .024, 3.05 - 1.25 * math.cos(a)), (1.65 + 1.38 * math.sin(a) - .05, .024, 3.05 - 1.25 * math.cos(a))], inn, (0, 1, 0)) for a in np.linspace(-1.9, 1.9, 9)]
    if i == 5: lay(big, .024, inn, .42); lay(star5(.5, 6, .45), .030, 'white')
    if i == 6: lay([(math.cos(a) * .30, math.sin(a) * .40) for a in np.linspace(0, TAU, 11)[:-1]], .024, inn, 1.0, (1.65, 2.95)); [lay([(math.cos(a) * .06, math.sin(a) * .08) for a in np.linspace(0, TAU, 7)[:-1]], .030, 'glow', 1.0, (1.65 + q * .10, 3.15)) for q in (-1, 1)]
    lay([(math.cos(a) * .85, math.sin(a) * .55) for a in np.linspace(0, TAU, 15)[:-1]], STEP + .012, ed, 1.0, (-1.55, 7.0)); lay([(math.cos(a) * .85, math.sin(a) * .55) for a in np.linspace(0, TAU, 15)[:-1]], STEP + .018, mid, .84, (-1.55, 7.0))


@prop(F, 64, n=8, ground=None)
def DormDrape(s, i):
    """What hangs at the window over the sea: 0 full curtains tied back, 1 vines, 2 a sail reefed up, 3 gauze with stars, 4 a pelmet of chain and iron, 5 icicles and white fur, 6 velvet in swags, 7 a roller blind on cogs. Slot Fabric."""
    dmats(s); x0, x1, y0, y1 = _window(); z = D - .24; top = y1 + .16

    def fall(xa, xb, ya, yb, m, tie=None, folds=5, w=.05):
        """A length of cloth from xa..xb at ya down to yb, drawn in at 'tie' (height, x, half width)."""
        Y = [ya, lerp(ya, yb, .3), lerp(ya, yb, .55), lerp(ya, yb, .75), yb]; 
        def at(u, y):
            a, b = xa, xb
            if tie:
                k = max(0, 1 - abs(y - tie[0]) / (abs(ya - tie[0]) if y > tie[0] else abs(yb - tie[0]) * 1.6 + 1e-6)); a, b = lerp(xa, tie[1] - tie[2], k), lerp(xb, tie[1] + tie[2], k)
            return (lerp(a, b, u), y, z + w * math.sin(u * folds * math.pi * 2))
        n = folds * 2
        for j in range(4):
            for k in range(n):
                q = [at(k / n, Y[j]), at((k + 1) / n, Y[j]), at((k + 1) / n, Y[j + 1]), at(k / n, Y[j + 1])]; [quadz(s, q, m, (0, 0, e)) for e in (-1, 1)]
    if i in (0, 3, 6):
        s.tube([(x0 - .5, top, z), (x1 + .5, top, z)], .04, 'gold', n=6); [ball(s, (q, top, z), .09, 'gold') for q in (x0 - .5, x1 + .5)]; [fall(*((x0 - .45, x0 + .55) if q < 0 else (x1 - .55, x1 + .45)), top - .02, .56, ('cloth', '', '', 'pad', '', '', 'cloth')[i], (1.75, q * 2.42, .14)) for q in (-1, 1)]; [s.belt((q * 2.42, 1.75, z), .17, .10, .08, .02, 'gold', n=8) for q in (-1, 1)]
        if i == 3: [star(s, (x, y, z - .08), .09, 'glow', .02) for x, y in ((-2.4, 3.2), (-2.1, 2.7), (2.2, 3.3), (2.5, 2.6), (-2.5, 1.1), (2.35, 1.0))]; [(s.tube([(x, top, z), (x, top - l, z)], .005, 'gold', n=3), star(s, (x, top - l - .08, z), .08, 'glow', .02)) for x, l in ((-1.2, .5), (-.6, .8), (0, .45), (.6, .9), (1.2, .55))]
        if i == 6: [s.tube(bend([(x, top, z - .04), (x + .55, top - .42, z - .12), (x + 1.1, top, z - .04)], 5), [.05, .13, .18, .18, .13, .05], 'pad', n=6) for x in (-2.2, -1.1, 0, 1.1)]; [s.spike((x, top - .02, z - .08), (x, top - .32, z - .08), .06, 'gold', n=5, steps=1) for x in (-1.1, 0, 1.1)]
    elif i == 1:
        P = [(x, top - .05 * math.sin(x * 3), z) for x in np.linspace(x0 - .4, x1 + .4, 12)]; s.tube(P, .04, 'barkt', n=5); [clump(s, p, .24, n=5, b=2) for p in P]; [(s.tube(bend([(x, top, z), (x + .06, top - l * .5, z), (x - .04, top - l, z)], 5), .012, 'green', n=3), [clump(s, (x + .03 * math.sin(k), top - .25 - .28 * k, z), .12, n=4, b=2) for k in range(int(l / .28))], flower(s, (x - .04, top - l - .05, z), .10, .08, j % 3)) for j, (x, l) in enumerate(((-2.45, 2.3), (-2.1, 1.3), (-1.3, .7), (.2, .55), (1.4, .8), (2.15, 1.5), (2.5, 2.2)))]; [ball(s, (x, top - .22, z - .06), .035, 'glow', 5, 3) for x in np.linspace(-2, 2, 7)]
    elif i == 2:
        s.tube([(x0 - .5, top, z), (x1 + .5, top, z)], .06, 'timbt', n=6); n = 8
        for k in range(n):
            a, b = lerp(x0 - .2, x1 + .2, k / n), lerp(x0 - .2, x1 + .2, (k + 1) / n); g = lambda x: .55 - .30 * math.cos((x / 2.5) * math.pi * 2) * .6; [quadz(s, [(a, top - .02, z), (b, top - .02, z), (b, top - .4 - g(b), z - .22), (a, top - .4 - g(a), z - .22)], 'cloth', (0, 0, e)) for e in (-1, 1)]; [quadz(s, [(a, top - .4 - g(a), z - .22), (b, top - .4 - g(b), z - .22), (b, top - .5 - g(b), z), (a, top - .5 - g(a), z)], 'padd', (0, 0, e)) for e in (-1, 1)]
        [s.tube([(x, top, z), (x, top - 1.1, z - .1)], .015, 'rope', n=3) for x in (-1.6, 0, 1.6)]; [fall(*((x0 - .5, x0 - .02) if q < 0 else (x1 + .02, x1 + .5)), top - .02, .56, 'cloth', None, 3) for q in (-1, 1)]
    elif i == 4:
        s.box((0, top + .06, z), (5.5, .26, .16), 'iron', bevel=.02); [ball(s, (x, top + .06, z - .09), .045, 'gold', 5, 3) for x in np.linspace(-2.5, 2.5, 9)]; [s.slab([(-.22, 0), (.22, 0), (.12, -.22), (0, -.40), (-.12, -.22)], .03, ('pad', 'leather')[k % 2], c=(x, top - .06, z)) for k, x in enumerate(np.linspace(-2.4, 2.4, 12))]; [fall(*((x0 - .5, x0 - .02) if q < 0 else (x1 + .02, x1 + .5)), top - .02, .56, 'cloth', None, 3) for q in (-1, 1)]
    elif i == 5:
        s.blob((0, top + .08, z), (2.8, .14, .16), 'snow', n=16, k=4); [s.spike((x, top + .02, z), (x, top - h_, z), .045, 'ice', n=5, steps=1) for x, h_ in zip(np.linspace(-2.6, 2.6, 23), [.3 + .28 * abs(math.sin(k * 1.9)) for k in range(23)])]; [fall(*((x0 - .5, x0 + .10) if q < 0 else (x1 - .10, x1 + .5)), top - .02, .56, 'cloth', (1.7, q * 2.5, .14), 3) for q in (-1, 1)]; [s.belt((q * 2.5, 1.7, z), .17, .12, .12, .04, 'white', n=8) for q in (-1, 1)]
    else:
        s.tube([(x0 - .3, top, z), (x1 + .3, top, z)], .10, 'cloth', n=9); [gear(s, (q * (x1 + .38), top, z), .20, 'brass', 10, .06, (0, 90, 0)) for q in (-1, 1)]; [quadz(s, [(x0 - .2, top - .05, z - .09), (x1 + .2, top - .05, z - .09), (x1 + .2, top - .75, z - .09), (x0 - .2, top - .75, z - .09)], 'cloth', (0, 0, e)) for e in (-1, 1)]; s.box((0, top - .77, z - .09), (5.0, .07, .05), 'brass', bevel=.01); s.tube([(x1 + .38, top - .18, z - .05), (x1 + .38, 1.5, z - .05)], .012, 'steel', n=3); ball(s, (x1 + .38, 1.46, z - .05), .05, 'red'); [gear(s, (x, top - .42, z - .10), .16, 'copper', 9, .01) for x in (-1.5, 0, 1.5)]
