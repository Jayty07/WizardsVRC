"""World 1's hub, part 5 (family Starfall): where people arrive, under the keep, facing the sun: the front of the hall of welcome with the
Headmaster's own door in it, the foot of his tower standing through the hall, the key desk that finds you a room of your own, and the common
room at the other end of the castle."""
import math

import numpy as np

from props import prop
from psxkit.paint import C
from props_starfall import F, TAU, arch_pts, half, mats, pierced, pt, quadz, surround
from props_starfall2 import arcbox, crescent, cushion, star5
from props_starfall3 import ball, bk, stuff
from psxkit.sculpt import bend


def owl(s, m='trim2', eye='gold', belly=None):
    """Somebody sitting up straight, .95 high, looking along -z."""
    s.blob((0, .42, 0), (.27, .40, .25), m, n=9, k=6); s.blob((0, .84, -.03), (.25, .20, .22), m, n=9, k=5); s.blob((0, .40, -.12), (.18, .28, .16), belly or m, n=8, k=5); [s.spike((q * .15, .95, -.04), (q * .24, 1.16, -.02), .07, m, n=4, steps=1) for q in (-1, 1)]
    for q in (-1, 1):
        s.blob((q * .10, .87, -.21), (.09, .09, .04), eye, n=8, k=3); s.blob((q * .10, .87, -.245), (.045, .05, .02), 'ink', n=6, k=3); s.slab([(0, 0), (.18, .10), (.22, .44), (.12, .72), (0, .66)], .07, m, c=(q * .24, .10, .10), rot=(0, 90 - q * 14, 0)); [s.spike((q * .10 + d, .05, -.18), (q * .10 + d, -.02, -.30), .035, eye, n=4, steps=1) for d in (-.05, .05)]
    s.spike((0, .84, -.22), (0, .72, -.31), .05, eye, n=4, steps=1)


@prop(F, 128, ground=None)
def FrontKeep(s):
    """The front of the hall people arrive before, under the keep: in the middle the door of the Headmaster's Tower (3.8 x 5.4, shut), stars and a moon in gold on it, deep in a porch with an owl either side and a plaque over it for its name; and an arch to walk through on each side, garlands across them. Slots Paint (the door), Glow, Leaf, Petal."""
    mats(s, 5.0); A = [(q * 7.5, 6.0, 0, 5.6, 'round') for q in (-1, 1)]; pierced(s, half(0), half(.9), 0, 7.49, 0, .9, A + [(0, 3.8, 0, 5.2, 'round')], 'twall', 'tpaper', 'ttrim')
    for x, w, f, h, k in A:
        [surround(s, x, w, f, h, z, .24, .40, k, 'ttrim', False, side) for z, side in ((0, -1), (.9, 1))]; P = bend([(x - 2.7, 4.4, -.2), (x, 3.7, -.3), (x + 2.7, 4.4, -.2)], 8); s.tube(P, .07, 'moss', n=4)
        for j, p in enumerate(P[1:-1]):
            s.blob(np.array(p) - [0, .10, 0], (.17, .15, .13), 'leaf', n=5, k=3); s.blob(np.array(p) + [0, -.14, -.12], (.10, .10, .08), 'petal' if j % 2 else 'lampg', n=6, k=3)
    # the door: two leaves of boards, a star across them both, a moon and its smaller stars, hinges like vines
    surround(s, 0, 3.8, 0, 5.2, 0, .5, .62, 'round', 'ttrim', False); surround(s, 0, 3.8, 0, 5.2, .30, .1, .26, 'round', 'gold', False); D = arch_pts(0, 3.8, 0, 5.2, 'round', 10); quadz(s, [(x, y, .52) for x, y in D], 'paint', (0, 0, -1))
    top = lambda x: 5.2 - 1.9 + math.sqrt(max(0, 1.9 ** 2 - x * x))
    for k in range(8):
        x = -1.9 + 3.8 * (k + .5) / 8; h = min(top(x - .22), top(x + .22)) - .04; s.box((x, h / 2, .49), (.43, h, .10), 'paint', bevel=.03)
    s.box((0, 2.55, .44), (.10, 5.0, .08), 'gold', bevel=.02)
    for y in (.75, 2.05, 4.05):
        for q in (-1, 1):
            w = min(1.78, top(1.0) if y < 4 else 1.35); s.tube(bend([(q * w, y, .42), (q * w * .6, y + .05, .41), (q * .34, y, .41)], 5), [(0, .10), (1, .035)], 'gold', n=5); s.tube(bend([(q * .55, y + .02, .41), (q * .36, y + .26, .41), (q * .58, y + .34, .41), (q * .64, y + .20, .41)], 6), [(0, .045), (1, .02)], 'gold', n=4); s.tube(bend([(q * .80, y + .02, .41), (q * .62, y - .24, .41), (q * .86, y - .30, .41), (q * .92, y - .16, .41)], 6), [(0, .045), (1, .02)], 'gold', n=4)
    s.slab([(.74 * p[0], .74 * p[1]) for p in star5(1, 8, .46)], .10, 'gold', c=(0, 3.10, .40), bulge=.04); s.ringtube((0, 3.10, .40), .80, .05, 'gold', n=20, k=4); s.blob((0, 3.10, .33), (.22, .22, .08), 'glow', n=10, k=4)
    s.slab(crescent(.34), .08, 'gold', c=(1.02, 4.42, .42), rot=(0, 180, 20)); [s.slab(star5(r, 5, .45), .06, 'gold', c=(x, y, .42)) for x, y, r in ((-1.05, 4.36, .17), (-.70, 4.70, .10), (.52, 4.84, .11), (-1.36, 3.90, .10), (1.40, 3.60, .09), (-1.40, 1.42, .13), (1.42, 1.40, .10), (-.98, 1.26, .08))]
    for q in (-1, 1):
        s.blob((q * .30, 1.62, .38), (.09, .13, .06), 'gold', n=7, k=4); s.ringtube((q * .30, 1.38, .33), .17, .032, 'gold', n=12, k=4)
    s.box((0, .03, -.42), (4.7, .10, 1.1), 'ttrim', bevel=.03)
    # what holds the porch up: a stepped buttress, an owl on it, a lamp held out
    for q in (-1, 1):
        s.rings([[(q * 3.05 + a * .52 * k, y, .05 - d * k2) for a, d in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, k, k2 in ((0, 1.0, 1.30), (.45, .92, 1.18), (3.3, .80, .90), (3.45, .98, 1.08), (3.75, 1.0, 1.10))], 'tstone', crease=20, cap0=False)
        with s.at((q * 3.05, 3.75, -.55), (0, -q * 16, 0), 1.25):
            owl(s, 'trim2', 'gold')
        s.tube(bend([(q * 3.05, 2.75, -.85), (q * 3.05, 2.70, -1.25), (q * 3.05, 2.95, -1.42)], 4), .05, 'gold', n=5)
        with s.at((q * 3.05, 2.45, -1.42)):
            s.lathe([(.10, -.10), (.24, 0), (.27, .10), (.22, .13)], 'gold', n=7); s.lathe([(.20, .12), (.25, .36), (.17, .60)], 'lampg', n=7); s.lathe([(.29, .58), (.16, .74), (.03, .86)], 'gold', n=7)
    s.box((0, 5.98, -.24), (5.5, .82, .24), 'darky', bevel=.04); [s.box((0, 5.98 + e * .43, -.27), (5.6, .10, .32), 'gold', bevel=.03) for e in (-1, 1)]; [s.box((q * 2.78, 5.98, -.27), (.12, .92, .32), 'gold', bevel=.03) for q in (-1, 1)]; [s.gem((q * 2.78, 6.62, -.27), .13, .42, 'glow', n=5) for q in (-1, 1)]


@prop(F, 64, ground=None)
def KeepFoot(s):
    """The foot of the Headmaster's Tower where it stands in the hall, behind its door: a half round of wall 2.8 deep from z .9, floor to ceiling, three lit slits, a gold band of moons, a cushioned bench right round it to sit on, a plaque for the settings on its nose (at z 3.9, 1.9 up). Slots Paint, Glow."""
    mats(s, 5.0); R, z0, A = 2.75, .9, np.linspace(-90, 90, 13)
    with s.at((0, 0, z0)):
        for a, b in zip(A, A[1:]):
            P, Q = pt(R, a), pt(R, b); n = pt(1, (a + b) / 2); quadz(s, [P + [0, y, 0] for y in (0, 7.45)] + [Q + [0, y, 0] for y in (7.45, 0)], 'twall', n)
        arcbox(s, R - .02, R + .16, 3.62, 3.92, -90, 90, 'ttrim', 12, ends=False); arcbox(s, R - .02, R + .20, 6.55, 6.95, -90, 90, 'ttrim', 12, ends=False); arcbox(s, R - .02, R + .10, .0, .75, -90, 90, 'ttrim', 12, ends=False)
        arcbox(s, R + .02, R + .56, 0, .40, -80, 80, 'darky', 12); arcbox(s, R + .04, R + .58, .40, .52, -79.5, 79.5, 'paint', 12)
        for k in range(9):
            a = -72 + 18 * k
            with s.at(pt(R + .14, a, 3.77), (0, a, 0)):
                s.slab(crescent(.12) if k % 2 else star5(.13, 5, .45), .05, 'gold', c=(0, 0, .02), rot=(0, 0, 30 if k % 2 else 0))
        for a in (-54, 54):
            with s.at(pt(R + .01, a, 4.35), (0, a, 0)):
                P = arch_pts(0, .62, 0, 1.65, 'point', 5); quadz(s, [(x, y, .03) for x, y in P], 'lampg', (0, 0, 1)); s.tube([(x * 1.2, y * 1.05 - .04, .05) for x, y in P], .08, 'ttrim', n=4); s.tube([(0, .02, .05), (0, 1.55, .05)], .03, 'darkt', n=3); s.box((0, -.08, .10), (1.0, .14, .26), 'ttrim', bevel=.03)
        with s.at((0, 1.95, R + .02)):                 # the plaque
            s.box((0, 0, .06), (1.86, 1.46, .14), 'darky', bevel=.03); [s.box((0, e * .74, .10), (2.0, .10, .20), 'gold', bevel=.03) for e in (-1, 1)]; [s.box((q * .96, 0, .10), (.10, 1.50, .20), 'gold', bevel=.03) for q in (-1, 1)]; s.slab(star5(.24, 5, .45), .08, 'gold', c=(0, .98, .12))
        for k, a in enumerate((-66, -36, 36, 66)):
            with s.at(pt(R + .24, a, .56), (0, a, 0)):
                cushion(s, (0, .15, .02), .46, .36, .15, 'paint')


@prop(F, 128)
def KeyWall(s):
    """The key desk, where you're given a room of your own: a counter of little drawers, over it a board of slate to press (2.36 x 1.74, its middle 1.98 up, at z .02), the keys of the dorms hanging either side of it with their tags, a gable like one of the dorm houses with a moon on it, lanterns, a bell, the book you sign and the quill beside it, and an owl on the roof with a key in its beak. 3.7 wide, 4.1 high, .8 deep, facing +z. Slots Paint (the gable), Glow."""
    stuff(s); T = ('coral', 'amber', 'teal', 'sky', 'plum', 'lime')
    s.box((0, .06, .08), (3.66, .12, .78), 'dark'); s.box((0, .45, .05), (3.54, .74, .68), 'plank', bevel=.02); s.box((0, .85, .07), (3.80, .08, .84), 'wood', bevel=.025)
    for j in range(3):
        for k in range(9):
            x, y = -1.52 + .38 * k, .21 + .235 * j; s.box((x, y, .40), (.33, .195, .035), 'wood', bevel=.012); ball(s, (x, y, .435), .022, 'brass', 6, 4)
    s.box((0, 2.00, -.16), (3.50, 2.24, .14), 'darkt'); s.box((0, 1.98, -.06), (2.46, 1.84, .10), 'ink'); [s.box((0, 1.98 + e * .95, -.03), (2.64, .09, .16), 'gold', bevel=.02) for e in (-1, 1)]; [s.box((q * 1.28, 1.98, -.03), (.09, 1.99, .16), 'gold', bevel=.02) for q in (-1, 1)]
    for q in (-1, 1):                          # the keys, each on its hook
        s.box((q * 1.52, 1.98, -.085), (.40, 1.96, .02), 'wteal')
        for j in range(6):
            for i in range(2):
                x, y = q * (1.42 + .20 * i), 2.80 - .325 * j; m = T[(j * 2 + i + (q > 0)) % 6]; s.tube([(x, y, -.08), (x, y, -.01), (x, y + .03, .0)], .010, 'brass', n=4)
                with s.at((x, y - .055, -.03), (0, 0, (j * 37 + i * 53) % 17 - 8)):
                    s.ringtube((0, 0, 0), .040, .011, 'gold', n=8, k=3); s.tube([(0, -.04, 0), (0, -.185, 0)], .011, 'gold', n=4); s.box((.022, -.165, 0), (.045, .040, .012), 'gold'); s.slab([(-.030, 0), (.030, 0), (.030, -.10), (0, -.13), (-.030, -.10)], .010, m, c=(-.045, -.02, .012), rot=(0, 0, -16))
        s.tube([(q * 1.80, .88, -.10), (q * 1.80, 1.5, -.10), (q * 1.80, 2.4, -.10), (q * 1.80, 3.14, -.10)], [.075, .055, .055, .075], 'wood', n=7); [s.belt((q * 1.80, y, -.10), .078, .078, .07, .02, 'gold', n=8) for y in (1.0, 2.0, 3.02)]
        s.tube(bend([(q * 1.80, 2.92, -.10), (q * 2.08, 3.00, .06), (q * 2.10, 2.82, .16)], 4), .020, 'gold', n=4)
        with s.at((q * 2.10, 2.40, .16)):
            s.lathe([(.05, -.04), (.12, 0), (.13, .05), (.10, .07)], 'gold', n=7); s.lathe([(.09, .06), (.115, .17), (.08, .28)], 'glow', n=7); s.lathe([(.14, .27), (.07, .35), (.015, .42)], 'gold', n=7)
    # the gable: a dorm house's roof and top window, its lamp lit
    s.box((0, 3.18, -.08), (3.86, .14, .36), 'wood', bevel=.03); s.slab([(-1.36, 0), (1.36, 0), (0, .92)], .20, 'cream', c=(0, 3.24, -.10))
    for q in (-1, 1):
        a = math.degrees(math.atan2(.92, 1.36)); L = math.hypot(.92, 1.36) + .34
        for j in range(5):
            u = (j + .5) / 5; x, y = q * (1.36 + .22) * (1 - u), 3.24 - .15 + (.92 + .15) * u; s.box((x, y + .04, -.08), (L / 5 + .05, .085, .46), 'paint', rot=(0, 0, -q * a + q * 5), bevel=.02)
    s.blob((0, 4.18, -.08), (.09, .09, .20), 'gold', n=7, k=4); s.slab(crescent(.19), .07, 'gold', c=(-.03, 3.60, .03), rot=(0, 0, 24)); s.slab(star5(.075, 5, .45), .05, 'gold', c=(.22, 3.70, .03)); [s.slab(star5(.05, 5, .45), .04, 'gold', c=(x, y, .03)) for x, y in ((-.42, 3.42), (.52, 3.40), (-.78, 3.34), (.86, 3.33))]
    [(s.box((q * 1.50, 3.36, -.08), (.42, .24, .34), 'tan', bevel=.02), s.box((q * 1.50, 3.51, -.08), (.52, .07, .44), 'paint', bevel=.02), s.box((q * 1.50, 3.37, .095), (.16, .14, .02), 'glow')) for q in (-1, 1)]
    with s.at((1.50, 3.54, -.08), (0, 180 + 22, 0), .46):          # who looks after it
        owl(s, 'tan', 'amber', 'cream')
    with s.at((1.42, 3.89, .10), (0, -22, 10)):
        s.ringtube((0, 0, 0), .035, .010, 'gold', n=8, k=3); s.tube([(.03, 0, 0), (.17, -.01, 0)], .010, 'gold', n=4); s.box((.155, -.028, 0), (.035, .040, .012), 'gold')
    # on the counter: the book you sign, a quill and its ink, a bell, a candle, somebody's tea
    with s.at((-.95, .90, .26), (0, 8, 0)):
        s.box((0, .018, 0), (.62, .035, .42), 'plum', bevel=.01); [s.slab([(q * .01, -.19), (q * .28, -.19), (q * .28, .19), (q * .01, .19)], .035, 'page', c=(0, .055, 0), rot=(-90, 0, 0)) for q in (-1, 1)]; [s.box((q * .15, .075, -.12 + .06 * k), (.20, .004, .012), 'ink') for q in (-1, 1) for k in range(5)]
    with s.at((-.50, .89, .28)):
        s.lathe([(.050, 0), (.055, .05), (.028, .08), (.034, .11)], 'navy', n=8, cap1='ink'); s.tube([(.09, .012, .02), (.30, .03, .10)], [.006, .004], 'white', n=3); s.slab([(0, 0), (.04, .05), (.05, .16), (0, .22), (-.03, .11)], .008, 'white', c=(.19, .022, .058), rot=(-84, -66, 0))
    with s.at((1.18, .89, .30)):
        s.lathe([(.11, 0), (.11, .02), (.095, .03)], 'dark', n=10, cap1='dark'); s.lathe([(.095, .035), (.085, .085), (.045, .115), (.012, .12)], 'gold', n=10); ball(s, (0, .135, 0), .018, 'gold', 6, 4)
    with s.at((.86, .89, .26)):
        s.lathe([(.075, 0), (.085, .015), (.03, .03), (.026, .05)], 'brass', n=8); s.lathe([(.028, .045), (.028, .12), (.010, .13)], 'white', n=7); s.spike((0, .13, 0), (0, .21, 0), .022, 'glow', n=5, steps=1)
    with s.at((-1.42, .89, .30)):
        s.lathe([(.07, 0), (.085, .012)], 'cream', n=9, cap1='cream'); s.lathe([(.034, .012), (.050, .05), (.052, .085), (.045, .080)], 'coral', n=8, cap1='tan'); s.ringtube((.062, .05, 0), .022, .007, 'coral', n=7, k=3)
    [bk(s, (1.55, .89 + .045 * k, .24), .26, .042, .19, ('teal', 'coral', 'navy')[k], (8, -14, 3)[k]) for k in range(3)]


@prop(F, 64)
def KettleHearth(s):
    """The common room's fire: a round stone hearth to sit about, 1.5 across, a copper hood over it on four iron legs, its chimney going up to the ceiling (7 high), a great kettle on its hook always just coming to the boil, mugs along the rim. Slot Flame."""
    stuff(s); s.paint('copper', 'metal', C(.72, .40, .25), n=1, dents=.1); s.lathe([(.86, 0), (.90, .10), (.82, .16), (.80, .44), (.92, .50), (.92, .58), (.66, .58), (.60, .40)], 'trim2', n=16, cap1='dark')
    for k in range(5):
        a = k * TAU / 5 + .3; s.tube([(.42 * math.cos(a), .42, .42 * math.sin(a)), (-.10 * math.cos(a), .56, -.10 * math.sin(a))], .075, 'darkt', n=6)
    for k in range(6):
        a = k * TAU / 6; r = .20 if k % 2 else .10; s.spike((r * math.cos(a), .46, r * math.sin(a)), (r * .5 * math.cos(a + .6), 1.05 + .16 * (k % 3), r * .5 * math.sin(a + .6)), .15, 'flame', n=5, curl=(.05 * math.cos(a), 0, .05 * math.sin(a)), steps=2)
    for k in range(4):
        a = math.radians(45 + 90 * k); s.tube([(.86 * math.cos(a), .5, .86 * math.sin(a)), (.80 * math.cos(a), 1.6, .80 * math.sin(a)), (.90 * math.cos(a), 2.55, .90 * math.sin(a))], .035, 'iron', n=5)
    s.lathe([(1.12, 2.50), (1.14, 2.62), (.98, 2.72), (.60, 3.20), (.34, 3.75), (.28, 4.0), (.27, 7.02)], 'copper', n=14, cap0='dark'); [s.belt((0, y, 0), r, r, .10, .03, 'brass', n=14) for y, r in ((2.58, 1.14), (4.02, .30), (5.5, .28), (6.85, .30))]; [ball(s, (1.13 * math.cos(a), 2.58, 1.13 * math.sin(a)), .035, 'brass', 5, 3) for a in np.linspace(0, TAU, 15)[:-1]]
    s.tube([(0, 2.7, 0), (0, 1.98, 0), (.05, 1.90, 0), (.0, 1.84, 0)], .018, 'iron', n=4)
    with s.at((0, 1.34, 0), (0, 30, 0)):
        s.blob((0, .14, 0), (.29, .22, .29), 'copper', n=11, k=6); s.lathe([(.15, .32), (.13, .37), (.03, .40)], 'copper', n=9); ball(s, (0, .425, 0), .03, 'dark', 6, 4); s.tube(bend([(-.20, .28, 0), (-.16, .56, 0), (0, .62, 0), (.16, .56, 0), (.20, .28, 0)], 8), .018, 'dark', n=5); s.tube(bend([(.24, .10, 0), (.38, .16, 0), (.42, .32, 0), (.50, .36, 0)], 5), [(0, .055), (1, .03)], 'copper', n=6)
    for k, a in enumerate((20, 75, 160, 210, 300)):
        with s.at((.79 * math.cos(math.radians(a)), .58, .79 * math.sin(math.radians(a))), (0, k * 70, 0)):
            m = ('coral', 'sky', 'amber', 'lime', 'plum')[k]; s.lathe([(.045, 0), (.052, .10), (.045, .10)], m, n=7, cap1='dark' if k % 2 else 'tan'); s.ringtube((.06, .055, 0), .028, .009, m, n=7, k=3)


@prop(F, 64)
def WayPost(s):
    """A post with two boards to point the way, 3.3 high, read looking along +z: the upper one points right (its middle at 0.35, 2.62), the lower one left (at -0.35, 2.02), each 2.3 x .46, their faces at z -.11; a lantern on top. Slots Paint, Glow."""
    stuff(s); s.tube([(0, 0, 0), (.02, 1.2, 0), (-.01, 2.3, 0), (0, 2.98, 0)], [.13, .10, .09, .10], 'woodt', n=7); s.lathe([(.30, 0), (.26, .10), (.15, .20)], 'trim2', n=8); [s.belt((0, y, 0), .115, .115, .07, .02, 'gold', n=7) for y in (.55, 1.62)]
    for q, y in ((1, 2.62), (-1, 2.02)):
        P = [(-1.15, -.23), (.92, -.23), (1.22, 0), (.92, .23), (-1.15, .23), (-1.02, 0)]
        with s.at((q * .35, y, -.10), (0, 0, q * 1.6)):
            s.slab([(q * a, b) for a, b in P], .07, 'plank'); s.slab([(q * a * .955, b * .80) for a, b in P], .015, 'paint', c=(0, 0, -.04)); [s.blob((q * x, 0, -.05), .035, 'gold', n=6, k=3) for x in (1.05,)]
    with s.at((0, 2.98, 0)):
        s.lathe([(.05, 0), (.14, .03), (.15, .08), (.11, .10)], 'gold', n=7); s.lathe([(.10, .09), (.13, .21), (.09, .33)], 'glow', n=7); s.lathe([(.16, .32), (.08, .42), (.015, .50)], 'gold', n=7)


@prop(F, 64)
def SetStand(s):
    """The settings' stand: a board of slate on a stand like a lectern (1.66 x 1.30, its middle 1.66 up, at z .0), cog, moon and speaking-horn over it for what it changes. 1.9 wide, 2.9 high, facing +z. Slot Paint."""
    stuff(s); s.lathe([(.46, 0), (.44, .07), (.16, .12)], 'woodt', n=9, sx=1.5); [s.tube(bend([(q * .55, .08, 0), (q * .50, .60, -.06), (q * .72, 1.0, -.08), (q * .74, 1.9, -.08)], 6), [(0, .06), (1, .045)], 'woodt', n=6) for q in (-1, 1)]; s.tube([(-.52, .55, -.05), (.52, .55, -.05)], .035, 'woodt', n=5)
    s.box((0, 1.66, -.09), (1.80, 1.44, .10), 'darkt', bevel=.02); s.box((0, 1.66, -.045), (1.70, 1.34, .03), 'ink'); [s.box((0, 1.66 + e * .70, -.03), (1.92, .08, .16), 'gold', bevel=.02) for e in (-1, 1)]; [s.box((q * .91, 1.66, -.03), (.08, 1.44, .16), 'gold', bevel=.02) for q in (-1, 1)]
    s.slab([(-.95, 0), (.95, 0), (.60, .20), (.26, .24), (0, .46), (-.26, .24), (-.60, .20)], .10, 'paint', c=(0, 2.40, -.07)); s.slab(crescent(.13), .05, 'gold', c=(-.02, 2.60, .0), rot=(0, 0, 24)); s.slab([((.12 if k % 2 else .085) * math.cos(TAU * (k + e) / 16), (.12 if k % 2 else .085) * math.sin(TAU * (k + e) / 16)) for k in range(16) for e in (.12, .88)], .05, 'steel', c=(-.52, 2.50, .0))
    s.tube([(.42, 2.50, .02), (.58, 2.51, .02), (.66, 2.52, .02)], [.028, .036, .10], 'brass', n=7); [s.blob((q * .95, 2.42, -.03), (.07, .07, .07), 'gold', n=6, k=4) for q in (-1, 1)]


@prop(F, 64, n=3, ground=None)
def NameBoard(s, i):
    """A board with a room's name on it, over its way in: 2.7, 3.4 or 4.3 wide (0, 1, 2), .66 high, its middle at the origin, read looking along +z (its face at z -.07); a gold rim, a star at each end, a moon on top. Slot Paint."""
    stuff(s); w = (2.7, 3.4, 4.3)[i] / 2; P = [(-w, -.24), (-w + .10, -.33), (w - .10, -.33), (w, -.24), (w, .24), (w - .10, .33), (-w + .10, .33), (-w, .24)]
    s.slab(P, .12, 'darkt'); s.slab([(x * (1 - .07 / w), y * .80) for x, y in P], .02, 'paint', c=(0, 0, -.062)); s.tube([(x, y, -.05) for x, y in P + P[:1]], .042, 'gold', n=4)
    for q in (-1, 1):
        s.slab(star5(.15, 5, .45), .10, 'gold', c=(q * (w + .02), 0, -.05)); s.tube([(q * w * .62, .33, 0), (q * w * .62, .50, .02)], .035, 'gold', n=4)
    s.slab(crescent(.14), .08, 'gold', c=(0, .44, -.02), rot=(0, 0, 90))
