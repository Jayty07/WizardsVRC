"""World 1's hub, part 3 (family Starfall): the rooms' split-level floors, what fills the rooms, and what the magic of the place moves about by itself.
Pieces for a wall have their backs on z = 0 and face +z; what hangs hangs from y 0."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card, clump, flower
from props_rooms import candle, leg, open_book, paw, shelf
from props_starfall import F, H, TAU, arch_pts, half, mats, pt, quadz
from props_starfall2 import crescent, cushion, star5
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec
from rooms_starfall import FLOORS


def _floor(name, plan):
    def make(s):
        mats(s, 99); plan.build(s)
    make.__name__ = 'Floor' + name; make.salt = repr(plan); prop(F, 32, ground=None)(make)


for _n, _p in FLOORS.items():
    _floor(_n, _p)


# ------------------------------------------------------------------ the Lantern Theatre
@prop(F, 64, ground=None)
def Proscenium(s):
    """The Lantern Theatre's end wall: a gilt arch, curtains gathered at its sides, a valance over it, and the blank for a screen 13.7 x 7.8 (its middle at y 7.2, its face at z 25.05).
    All of it is beside the screen, above it, below it or behind it. In the room's own frame, facing -z. Slots Fabric (velvet), Glow, Crystal."""
    mats(s, 99); Y, w, h = 7.2, 6.85, 3.9
    s.box((0, Y, 25.32), (2 * w + .5, 2 * h + .5, .40), 'night'); [s.box((0, Y + q * (h + .22), 25.22), (2 * w + .9, .34, .42), 'gold', bevel=.04) for q in (-1, 1)]; [s.box((q * (w + .22), Y, 25.22), (.34, 2 * h + .1, .42), 'gold', bevel=.04) for q in (-1, 1)]
    for q in (-1, 1):
        def drape(u, v, q=q):               # gathered at the waist, spilling on the step
            a = .30 * math.exp(-((v - .60) / .16) ** 2); wd = 2.7 * (1 - a * 2.2) * (1 if v < .6 else 1 + .25 * (v - .6)); x0 = 10.15 - .2 * a
            return vec(q * (x0 - wd * (1 - u) * (1 if q else 1)), 13.0 - 12.5 * v, 25.62 + .16 * math.sin(u * 34 + 1.5 * math.sin(v * 5)))
        s.sheet(drape, 18, 9, .05, 'cloth'); s.belt((q * 9.72, 5.45, 25.62), .62, .24, .26, .06, 'gold', n=10); [s.spike((q * (9.5 + .3 * k), 5.3, 25.40), (q * (9.45 + .34 * k), 4.3, 25.40), .16, 'gold', n=6, steps=2) for k in (0, 1)]
        s.rings([[(q * (11.4 + a * d), y, 25.4 + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::q] for y, d in ((0, .95), (.9, .95), (1.1, .72), (1.4, .60), (6.5, .54), (11.6, .60), (11.9, .78), (12.3, .95), (13.0, .95))], 'trim2', crease=20)
        for k in range(6):                  # a vine of stars up each pillar
            s.slab(star5(.30 if k % 2 else .22, 5, .45), .12, 'gold', c=(q * (11.4 + .22 * math.sin(k * 2.1)), 2.4 + k * 1.65, 24.80), rot=(0, 180, 12 * k))
        s.tube(bend([(q * 11.7, 1.4, 24.80), (q * 11.1, 4.0, 24.78), (q * 11.7, 7.0, 24.78), (q * 11.1, 9.8, 24.78), (q * 11.5, 11.8, 24.80)], 12), .07, 'gold', n=4)
        s.slab(crescent(.62), .16, 'gold', c=(q * 13.3, 8.4, 25.7), rot=(0, 180, 0)); [s.gem((q * (13.3 + dx), 8.4 + dy, 25.6), .13, .34, 'crystal', n=6) for dx, dy in ((.05, .05), (-.7, -1.0), (.62, -1.3), (.1, 1.4))]
    # over the top: a swagged valance, and a sun with the moon asleep in it
    s.sheet(lambda u, v: vec((u - .5) * 21.6, 13.0 - (1.05 + .55 * abs(math.sin(u * math.pi * 6))) * v, 25.36 + .10 * math.sin(u * 90) * (.4 + v)), 48, 3, .06, 'cloth'); [s.spike(((k + .5) / 36 * 21.6 - 10.8, 12.0 - .55 * abs(math.sin((k + .5) / 36 * math.pi * 6)), 25.34), ((k + .5) / 36 * 21.6 - 10.8, 11.62 - .55 * abs(math.sin((k + .5) / 36 * math.pi * 6)), 25.34), .10, 'gold', n=4, steps=1) for k in range(36)]
    s.rings([[(x, y, z) for x, y in ((-12.6, 12.95), (12.6, 12.95), (12.4, 13.5), (3.2, 13.62), (0, 14.25), (-3.2, 13.62), (-12.4, 13.5))] for z in (24.7, 25.9)][::-1], 'trim2', crease=20)
    s.slab([(1.5 * (1 if k % 2 == 0 else .66) * math.sin(k * TAU / 32), 1.5 * (1 if k % 2 == 0 else .66) * math.cos(k * TAU / 32)) for k in range(32)], .20, 'gold', c=(0, 13.35, 24.62), rot=(0, 180, 0)); s.blob((0, 13.35, 24.50), (.88, .88, .20), 'glow', n=14, k=4); s.slab(crescent(.74), .14, 'steel', c=(-.12, 13.35, 24.34), rot=(0, 180, 0))
    # its foot: shells with a flame in each, and flowers between
    for k in range(9):
        x = -8.8 + 2.2 * k; z = 24.35 - .3 * (1 - (x / 9) ** 2) + .25; s.spike((x, .42, z + .1), (x, .98, z - .12), .32, 'gold', n=8, steps=2, flat=(1.0, .5)); s.blob((x, .72, z + .24), (.17, .22, .12), 'glow', n=7, k=4)
        k < 8 and [flower(s, (x + 1.1 + d, .42, z + .35 + .1 * (j % 2)), .34 + .08 * j, .13, (k + j) % 3) for j, d in enumerate((-.35, 0, .35))]


@prop(F, 64, ground=None, n=4)
def Poster(s, i):
    """A gilt case with bulbs round it for what's showing, 1.7 x 2.4, the picture cut in paper: 0 a tower under a great moon, 1 a ship in a storm, 2 a dragon asleep round a star, 3 a lantern in a wood. Middle at the origin. Slot Glow."""
    mats(s, 99); s.box((0, 0, .06), (1.74, 2.44, .12), 'gold', bevel=.03); s.box((0, 0, .125), (1.44, 2.14, .03), ('night', 'steel', 'dark', 'moss')[i]); [s.blob((q * .79, y, .14), .055, 'glow', n=5, k=3) for q in (-1, 1) for y in np.linspace(-1.1, 1.1, 8)]; [s.blob((x, q * 1.14, .14), .055, 'glow', n=5, k=3) for q in (-1, 1) for x in np.linspace(-.6, .6, 5)]
    disc = lambda x, y, r, m, z=.15, n=16: s.slab([(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]], .02, m, c=(x, y, z))
    if i == 0:
        disc(.12, .30, .52, 'wax'); s.slab([(-.72, -1.07), (.72, -1.07), (.72, -.6), (.3, -.35), (-.1, -.55), (-.72, -.2)], .03, 'dark', c=(0, 0, .17)); s.slab([(-.12, -.5), (.12, -.5), (.09, .35), (.17, .38), (0, .82), (-.17, .38), (-.09, .35)], .03, 'dark', c=(-.2, 0, .18)); disc(-.2, .22, .045, 'glow', .20, 8); [disc(x, y, .03, 'glow', .15, 5) for x, y in ((-.5, .85), (.55, .95), (-.6, .4), (.6, -.1))]
    elif i == 1:
        disc(-.35, .62, .2, 'wax'); [s.slab([(-.72 + .24 * k, -1.07 if k in (0, 6) else y + .12 * ((k + j) % 2)) for k in range(7)] + [(.72, -1.07), (-.72, -1.07)][:0], .02, 'steel', c=(0, 0, .16 + .02 * j)) if False else s.slab([(-.72, -1.07), (.72, -1.07)] + [(.72 - .24 * k, y + .13 * ((k + j) % 2)) for k in range(7)], .02, ('steel', 'pad')[j % 2], c=(0, 0, .15 + .03 * j)) for j, y in enumerate((-.35, -.62, -.85))]
        s.slab([(-.42, -.35), (.36, -.35), (.52, -.08), (-.5, -.12)], .03, 'wood', c=(0, 0, .17), rot=(0, 0, 9)); [s.slab([(0, 0), (.0, h_), (w_, h_ * .35)], .02, 'page', c=(x, -.05, .18), rot=(0, 0, 9)) for x, h_, w_ in ((-.12, .72, .38), (-.18, .6, -.28))]
    elif i == 2:
        P = [vec(r * math.cos(a), r * math.sin(a) - .1, .17) for r, a in ((.56 - .036 * k, .3 + k * .62) for k in range(11))]; s.tube(P, [.14, .15, .15, .14, .13, .12, .10, .08, .06, .05, .03], 'moss', n=6, flat=(1, .4)); s.blob(P[0] + vec(.06, .10, .03), (.17, .13, .07), 'moss', n=7, k=4); [s.spike(P[0] + vec(.02 + .08 * q, .18, .03), P[0] + vec(-.06 + .1 * q, .34, .03), .03, 'gold', n=4, steps=1) for q in (0, 1)]; s.slab(star5(.20, 5, .45), .03, 'glow', c=(0, -.1, .17)); [s.slab(star5(.06, 5, .45), .02, 'gold', c=(x, y, .15)) for x, y in ((-.5, .85), (.45, .92), (.55, -.9), (-.55, -.85), (0, .75))]
    else:
        [s.slab([(-.05, -1.07), (.05, -1.07), (.03, 1.07), (-.03, 1.07)], .02, 'dark', c=(x, 0, .15)) for x in (-.6, -.42, .38, .62)]; s.tube([(-.5, .7, .17), (0, .62, .17)], .025, 'dark', n=4); s.tube([(0, .62, .17), (0, .3, .17)], .012, 'rope', n=3); s.gem((0, .02, .19), .22, .60, 'glow', n=8); s.belt((0, .26, .19), .12, .06, .06, .02, 'gold', n=8); [disc(x, y, .035, 'glow', .16, 6) for x, y in ((-.3, -.5), (.25, -.7), (.5, .2), (-.2, .9))]; s.slab([(-.72, -1.07), (.72, -1.07), (.72, -.8), (.3, -.72), (-.2, -.86), (-.72, -.76)], .02, 'leafd' if 'leafd' in s.paints else 'moss', c=(0, 0, .16))


@prop(F, 64)
def MagicLantern(s):
    """The theatre's projector: a brass lantern on a mahogany stand, a dragon's mouth for a chimney, reels like moons, its eye towards +z, 1.7 up. Slot Glow."""
    mats(s, 99); [leg(s, (a, 1.1, b), (a * 1.7, 0, b * 1.7), .07, 'darkt') if False else s.tube([(a, 1.1, b), (a * 1.8, 0, b * 1.8)], [.07, .05], 'darkt', n=5) for a in (-.28, .28) for b in (-.3, .3)]; s.box((0, 1.12, 0), (.9, .10, 1.1), 'darky', bevel=.02); s.box((0, 1.62, -.12), (.62, .86, .78), 'brass', bevel=.05)
    s.lathe([(.30, 0), (.30, .16), (.22, .20), (.22, .42), (.30, .46), (.33, .60)], 'gold', n=12) if False else [s.rings([s.ring((0, 0, 0), r0, r0, 12), s.ring((0, y1 - y0, 0), r1, r1, 12)], m, crease=30) if False else s.tube([(0, 1.66, .27 + y0), (0, 1.66, .27 + y1)], [r0, r1], m, n=12) for y0, y1, r0, r1, m in ((0, .30, .20, .20, 'gold'), (.30, .36, .27, .27, 'brass'), (.36, .62, .24, .30, 'gold'))]; s.blob((0, 1.66, .86), (.24, .24, .06), 'glow', n=10, k=4)
    s.tube(bend([(0, 2.02, -.2), (0, 2.45, -.24), (.05, 2.7, -.1), (.08, 2.72, .16)], 6), [(0, .13), (.4, .10), (.75, .11), (1, .13)], 'brass', n=8); [s.spike((.08 + q * .08, 2.80, .02), (.08 + q * .13, 2.98, -.10), .035, 'gold', n=4, steps=1) for q in (-1, 1)]; [s.blob((.08 + q * .09, 2.80, .14), .03, 'glow', n=5, k=3) for q in (-1, 1)]
    for q, r in ((-1, .44), (1, .36)):
        s.tube([(q * .34, 1.95, -.2), (q * .46, 2.15, -.2)], .04, 'iron', n=5); s.tube([(q * .44, 2.2, -.2), (q * .52, 2.2, -.2)], r, 'steel', n=16); s.tube([(q * .42, 2.2, -.2), (q * .54, 2.2, -.2)], r * .3, 'gold', n=8); [s.blob((q * .53, 2.2 + r * .62 * math.sin(a), -.2 + r * .62 * math.cos(a)), (.02, r * .17, r * .17), 'night', n=6, k=3) for a in np.linspace(0, TAU, 6)[:-1]]
    s.tube([(.31, 1.5, -.3), (.55, 1.5, -.3), (.55, 1.34, -.3)], .03, 'iron', n=4); s.blob((.55, 1.30, -.3), .06, 'darkt', n=6, k=3)


@prop(F, 64)
def Stanchion(s):
    """Two brass posts with a velvet rope between them, 1.7 apart along x. Slot Fabric."""
    mats(s, 99); [(s.lathe([(.20, 0), (.20, .04), (.06, .09), (.04, .16), (.04, .84), (.07, .88), (0, .98)], 'gold', n=9) if q == 0 else None) for q in ()]
    for q in (-1, 1):
        with s.at((q * .85, 0, 0)):
            s.lathe([(.20, 0), (.20, .04), (.06, .09), (.04, .16), (.04, .84), (.07, .88), (0, 1.0)], 'gold', n=9)
    s.tube(bend([(-.82, .82, 0), (-.4, .58, 0), (0, .50, 0), (.4, .58, 0), (.82, .82, 0)], 9), .045, 'cloth', n=6)


@prop(F, 64, ground=None)
def PopTub(s):
    """A striped tub of popcorn, popping as it floats by, .5 tall. Slot Paint."""
    mats(s, 99); N = 12
    for k in range(N):
        a0, a1 = TAU * k / N, TAU * (k + 1) / N; quadz(s, [(.13 * math.cos(a0), 0, .13 * math.sin(a0)), (.13 * math.cos(a1), 0, .13 * math.sin(a1)), (.20 * math.cos(a1), .32, .20 * math.sin(a1)), (.20 * math.cos(a0), .32, .20 * math.sin(a0))], ('paint', 'white')[k % 2], (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)))
    r = np.random.default_rng(3); [s.blob((.13 * math.cos(k * 2.4) * (k % 3) / 2, .33 + .05 * (k % 2), .13 * math.sin(k * 2.4) * (k % 3) / 2), (.065, .055, .06), ('page', 'white', 'wax')[k % 3], n=5, k=3) for k in range(10)]; [s.blob((.05 * math.cos(k * 2.1) * (1 + k * .5), .50 + .11 * k - .01 * k * k, .05 * math.sin(k * 2.1) * (1 + k * .5)), .040, ('page', 'white')[k % 2], n=5, k=3) for k in range(6)]


# ------------------------------------------------------------------ what people leave about
HUES = dict(blue=(.27, .40, .78), teal=(.20, .58, .58), green=(.32, .62, .34), pink=(.94, .56, .72), plum=(.48, .26, .56), amber=(.95, .66, .26), sky=(.56, .80, .96), coral=(.93, .45, .36), cream=(.96, .88, .74), navy=(.16, .17, .38), lime=(.68, .84, .36), tan=(.80, .62, .42), char=(.24, .21, .28))


def stuff(s, step=99):
    mats(s, step)
    for n, c in HUES.items():
        s.paint(n, 'plain', C(*c), brush=.3); s.paint('w' + n, 'cloth', C(*c), folds=1)


def bk(s, p, w, h, d, m, yaw=0, tilt=0):
    """A book lying flat, h thick."""
    with s.at(p, (tilt, yaw, 0)):
        s.box((0, h / 2, 0), (w, h, d), m, bevel=.012); s.box((.02, h / 2, 0), (w * .98, h * .66, d * .93), 'page')


def paper(s, p, w=.21, d=.29, yaw=0, m='page', curl=.03):
    with s.at(p, (0, yaw, 0)):
        for (a, ha), (b, hb) in (((-.5, .004), (.12, .006)), ((.12, .006), (.5, curl))):
            for e in (1, -1):
                quadz(s, [(a * w, ha, -d / 2), (b * w, hb, -d / 2), (b * w, hb, d / 2), (a * w, ha, d / 2)], m, (0, e, 0))


def mug(s, p, m='paint', r=.048, h=.10, full='woody'):
    with s.at(p):
        s.lathe([(r * .9, 0), (r, h * .5), (r, h)], m, n=8, cap1=full); s.ringtube((r * 1.35, h * .5, 0), h * .28, .010, m, n=7, k=4)


def vial(s, p, m, r=.045, h=.20):
    with s.at(p):
        s.lathe([(r * .8, 0), (r, h * .12), (r, h * .45), (r * .34, h * .66), (r * .34, h * .88)], m, n=7); s.lathe([(r * .30, h * .86), (r * .36, h)], 'tan', n=5)


def ball(s, p, r, m, n=7, k=5):
    s.blob(p, r, m, n=n, k=k)


@prop(F, 64, n=12, ground=None)
def Litter(s, i):
    """What's been left on a table, .7 across, its foot at y 0: 0 letters and a quill, 1 tea for two, 2 a spell half read, 3 cards, 4 maps and a compass, 5 potions, 6 flowers and post, 7 fruit and cheese, 8 last night's plates, 9 toys, 10 knitting, 11 a crystal ball. Slots Paint, Glow."""
    stuff(s); r = np.random.default_rng(i)
    if i == 0:
        paper(s, (-.05, 0, .05), yaw=12); paper(s, (.14, .003, -.02), yaw=-20); paper(s, (-.22, .002, -.10), yaw=48); s.slab([(-.11, -.07), (.11, -.07), (.11, .07), (-.11, .07)], .012, 'cream', c=(.22, .012, .20), rot=(90, 24, 0)); ball(s, (.22, .022, .20), (.024, .010, .024), 'red', 6, 3); s.lathe([(.05, 0), (.055, .05), (.03, .075), (.034, .085)], 'navy', n=8); s.tube([(0, .05, 0), (.05, .22, .02), (.13, .36, .03)], [(0, .006), (.3, .02), (1, .004)], 'white', n=4, flat=(1.6, .3)); candle(s, (-.24, 0, .20), .16, .03, 'brass')
    elif i == 1:
        with s.at((0, 0, -.04)):
            s.lathe([(.07, 0), (.12, .05), (.125, .11), (.06, .17), (.055, .18)], 'pad', n=10); s.lathe([(.06, .18), (.03, .21), (.012, .22)], 'pad', n=8); ball(s, (0, .235, 0), .018, 'gold', 5, 3); s.tube(bend([(.11, .07, 0), (.18, .10, 0), (.21, .18, 0)], 4), [(0, .03), (1, .014)], 'pad', n=6); s.ringtube((-.15, .11, 0), .055, .013, 'pad', n=8, k=4)
        for x, z in ((-.24, .16), (.24, .16)):
            with s.at((x, 0, z)):
                s.lathe([(.05, .004), (.085, .014)], 'white', n=9, cap1='white')
            mug(s, (x, .012, z), 'white', .042, .07)
        s.lathe([(.05, 0), (.13, .02)], 'white', n=10, cap1='white') if False else None
        with s.at((.02, 0, .25)):
            s.lathe([(.05, 0), (.12, .018)], 'cream', n=10, cap1='cream'); [ball(s, (.05 * math.cos(a), .03 + .012 * (k % 2), .05 * math.sin(a)), (.036, .012, .036), ('tan', 'amber')[k % 2], 7, 3) for k, a in enumerate((0, 1.3, 2.6, 3.9, 5.2))]
        ball(s, (-.12, .03, -.20), (.035, .03, .035), 'white', 6, 3)
    elif i == 2:
        with s.at((0, 0, .04)):
            open_book(s, .30, .36) if False else [s.rings([[(q * x, y, z) for x, y in ((.005, .02), (.08, .055), (.20, .045), (.21, .02), (.005, .008))][::q] for z in (-.15, .15)], 'page', crease=20) for q in (-1, 1)]; s.box((0, .006, 0), (.45, .012, .33), 'plum'); [s.slab(star5(.045 + .02 * k, 5, .45), .008, 'glow', c=(.10 * math.sin(k * 2.2), .12 + .09 * k, .06 * math.cos(k * 1.7)), rot=(70, 40 * k, 0)) for k in range(4)]
        candle(s, (-.27, 0, -.16), .20, .03, 'brass'); bk(s, (.24, 0, -.20), .18, .05, .24, 'b2', 14); bk(s, (.23, .05, -.20), .16, .04, .21, 'b4', -8)
    elif i == 3:
        for k in range(5):
            with s.at((-.12 + .05 * k, .004 + .003 * k, .08 - .012 * abs(k - 2)), (0, -24 + 12 * k, 0)):
                quadz(s, [(-.045, 0, -.065), (.045, 0, -.065), (.045, 0, .065), (-.045, 0, .065)], 'white', (0, 1, 0)); s.gem((0, .002, 0), .020, .008, ('red', 'navy')[k % 2], n=4)
        s.box((.20, .025, -.06), (.10, .05, .14), 'b1', rot=(0, 20, 0)); [ball(s, (.18 + .05 * math.cos(k), .008 + .012 * (k % 3), .16 + .04 * math.sin(k * 2)), (.022, .008, .022), 'gold', 7, 3) for k in range(7)]; [s.box((-.16 + .09 * k, .022, -.14 + .03 * k), (.044, .044, .044), ('red', 'cream')[k], rot=(0, 30 * k + 12, 0), bevel=.006) for k in (0, 1)]; mug(s, (-.27, 0, .0), 'tan', .05, .11, 'amber')
    elif i == 4:
        paper(s, (0, 0, 0), .52, .36, 14, 'tan', .012); s.tube([(-.32, .03, .15), (.16, .03, .25)], .03, 'page', n=7); s.tube([(-.10, .03, .195), (-.06, .03, .205)], .034, 'red', n=7)
        with s.at((.08, .008, -.04)):
            s.lathe([(.06, 0), (.062, .02)], 'gold', n=12, cap1='white'); s.slab([(-.008, 0), (0, .048), (.008, 0), (0, -.048)], .006, 'red', c=(0, .026, 0), rot=(90, 30, 0))
        s.ringtube((.26, .025, -.12), .06, .010, 'brass', n=12, k=4, rot=(90, 0, 0)); s.tube([(.21, .025, -.08), (.12, .02, -.02 + .04)], .012, 'dark', n=5); s.lathe([(.05, 0), (.03, .04), (.02, .10)], 'brass', n=7) if False else None; [s.tube([(-.24, .0, -.10), (-.26 + .02 * q, .20, -.12)], .007, 'brass', n=4) for q in (0, 1)]
    elif i == 5:
        s.box((0, .05, -.08), (.50, .02, .12), 'wood'); s.box((0, .13, -.08), (.50, .02, .12), 'wood'); [s.box((q * .24, .08, -.08), (.02, .16, .12), 'wood') for q in (-1, 1)]; [vial(s, (-.18 + .09 * k, .06, -.08), ('coral', 'lime', 'sky', 'plum', 'amber')[k], .034, .20) for k in range(5)]
        with s.at((.18, 0, .14)):
            s.lathe([(.05, 0), (.06, .02), (.09, .10), (.085, .11), (.06, .05)], 'stone', n=9, cap1='lime')
        s.tube([(.18, .06, .14), (.27, .20, .16)], [.018, .012], 'stone', n=5); vial(s, (-.18, 0, .14), 'glow', .06, .20); [ball(s, (-.18 + .03 * math.sin(k * 2), .24 + .05 * k, .14), .018 - .003 * k, 'glow', 5, 3) for k in range(4)]; clump(s, (0, .03, .18), .06, n=6, b=3)
    elif i == 6:
        with s.at((-.02, 0, -.04)):
            s.lathe([(.06, 0), (.09, .06), (.08, .14), (.045, .19), (.06, .22)], 'pad', n=9)
        [flower(s, (-.02 + .05 * math.cos(k * 1.1), .18, -.04 + .05 * math.sin(k * 1.1)), .20 + .05 * (k % 3), .055, k % 3) for k in range(6)]; paper(s, (.18, 0, .14), .16, .11, 20, 'cream', .01); paper(s, (.20, .004, .10), .16, .11, -10, 'sky', .01); ball(s, (.18, .012, .14), (.018, .008, .018), 'red', 6, 3); bk(s, (-.20, 0, .16), .15, .035, .20, 'b5', 30)
    elif i == 7:
        with s.at((-.06, 0, -.05)):
            s.lathe([(.07, 0), (.05, .03), (.15, .09), (.17, .10), (.14, .09)], 'wood', n=10, cap1='wood')
        for k, (x, y, z, m) in enumerate(((-.12, .13, -.07, 'red'), (-.02, .13, -.10, 'amber'), (-.04, .13, .02, 'lime'), (-.07, .19, -.05, 'coral'))):
            ball(s, (x, y, z), .055, m); s.tube([(x, y + .045, z), (x + .01, y + .075, z)], .006, 'dark', n=3)
        [ball(s, (.06 + .025 * (k % 3), .10 - .022 * (k // 3), -.01 + .02 * (k % 2)), .021, 'plum', 5, 4) for k in range(8)]; s.box((.18, .012, .14), (.26, .02, .18), 'wood', rot=(0, 16, 0), bevel=.005); s.rings([[(.14, .022, .08), (.26, .022, .14), (.14, .022, .18)], [(.14, .09, .08), (.26, .09, .14), (.14, .09, .18)]], 'amber', crease=20); s.box((.20, .028, .21), (.16, .008, .022), 'steel', rot=(0, 24, 0)); s.box((.29, .030, .17), (.07, .02, .024), 'dark', rot=(0, 24, 0))
    elif i == 8:
        for k in range(4):
            with s.at((-.12 + .008 * k, .018 * k, -.02), (0, 30 * k, 3 if k == 3 else 0)):
                s.lathe([(.06, 0), (.12, .018)], ('white', 'sky')[k % 2], n=11, cap1=('white', 'sky')[k % 2])
        s.tube([(-.20, .085, -.02), (-.04, .085, .03)], .007, 'steel', n=4); mug(s, (.12, 0, -.12), 'pad', .05, .10, 'char'); mug(s, (.22, 0, .02), 'white', .05, .10, 'char'); s.lathe([(0, 0)], 'white') if False else None
        with s.at((.14, .05, .16), (90, 40, 0)):
            s.lathe([(.045, -.05), (.05, 0), (.05, .05)], 'amber', n=8, cap0='char', cap1='amber')
        ball(s, (-.18, .012, .20), (.05, .014, .03), 'tan', 6, 3); s.sheet(lambda u, v: vec(.02 + .2 * u, .012 + .02 * math.sin(u * 5) * math.sin(v * 6), .16 + .14 * v), 4, 4, .006, 'wcoral')
    elif i == 9:
        s.tube(bend([(-.22, .05, 0), (-.10, .08, .02), (.04, .06, 0), (.10, .14, 0), (.16, .17, 0)], 8), [(0, .008), (.4, .045), (.7, .04), (1, .035)], 'green', n=6); [s.slab([(0, 0), (.10, .10), (.02, .13), (-.05, .08)], .010, 'lime', c=(-.04, .10, q * .03), rot=(q * 50, 0, 0)) for q in (-1, 1)]; [s.tube([(x, .06, q * .03), (x, 0, q * .04)], .014, 'green', n=4) for x in (-.10, .04) for q in (-1, 1)]; ball(s, (.19, .17, 0), (.04, .028, .026), 'green', 6, 4)
        [s.box((x, y + .035, z), (.07, .07, .07), m, rot=(0, a, 0), bevel=.008) for x, y, z, a, m in ((.18, 0, .16, 10, 'red'), (.10, 0, .19, 40, 'blue'), (.15, .07, .17, 25, 'amber'))]
        with s.at((-.18, .05, .18), (0, 0, 14)):
            s.lathe([(0, -.05), (.06, .02), (.06, .035), (.015, .05), (.012, .08)], 'coral', n=9)
    elif i == 10:
        with s.at((-.04, 0, 0)):
            s.lathe([(.13, 0), (.17, .10), (.18, .13), (.15, .12)], 'tan', n=11, cap1='dark'); [s.belt((0, y, 0), .135 + y * .30, .135 + y * .30, .014, .010, 'wood', n=11) for y in (.03, .08)]
        [ball(s, (x, .14, z), .075, m) for x, z, m in ((-.10, .02, 'coral'), (.02, -.05, 'sky'), (.0, .07, 'amber'))]; [s.tube([(-.06 + .05 * q, .12, 0), (.02 + .10 * q, .36, .02)], .008, 'woodt', n=4) for q in (-1, 1)]; s.tube(bend([(.02, .11, .09), (.16, .02, .16), (.24, .008, .02), (.30, .008, .14)], 9), .006, 'amber', n=3); s.sheet(lambda u, v: vec(.16 + .16 * u, .012 + .02 * math.sin(v * 9), -.26 + .22 * v), 3, 6, .012, 'wcoral')
    else:
        s.lathe([(.10, 0), (.06, .03), (.05, .06), (.085, .09)], 'gold', n=9); ball(s, (0, .19, 0), .13, 'glow', 11, 7); s.tube(bend([(-.09, .20, .09), (.0, .27, .10), (.09, .17, .09)], 6), .010, 'white', n=4); [ball(s, (.05 * math.cos(k * 2.1), .19 + .05 * math.sin(k * 2.7), .115), .012, 'white', 4, 3) for k in range(4)]
        for k in range(4):
            with s.at((-.24 + .15 * k, .004, .20 + .02 * (k % 2)), (0, 14 * k - 20, 0)):
                quadz(s, [(-.045, 0, -.07), (.045, 0, -.07), (.045, 0, .07), (-.045, 0, .07)], ('navy', 'plum')[k % 2], (0, 1, 0)); s.slab(star5(.028, 5, .45), .006, 'gold', c=(0, .003, 0), rot=(90, 0, 0))
        s.sheet(lambda u, v: vec((u - .5) * .62, .004 + .0 * u, (v - .5) * .5), 3, 3, .003, 'wplum') if False else None


@prop(F, 64, n=10)
def Heap(s, i):
    """What's been left on the floor, 1.2 across: 0 a school bag, 1 a leaning tower of books, 2 pillows and a patchwork blanket, 3 parcels, 4 umbrellas and a broom in a stand, 5 a waste basket and paper birds that didn't fly, 6 toys, 7 rolled rugs, 8 boots by a mat, 9 bottles in a crate. Slots Paint, Glow."""
    stuff(s); r = np.random.default_rng(i + 40)
    if i == 0:
        with s.at((0, 0, 0), (0, 0, 8)):
            s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, .20, .13), (.10, .24, .16), (.30, .23, .13), (.38, .19, .07))], 'leather', crease=35); s.slab([(-.22, 0), (.22, 0), (.20, -.20), (0, -.25), (-.20, -.20)], .02, 'wood', c=(0, .37, .15), rot=(-12, 0, 0)); s.box((0, .17, .20), (.07, .05, .03), 'gold'); s.tube(bend([(-.20, .34, -.06), (-.30, .52, -.05), (.10, .60, -.05), (.20, .36, -.06)], 9), .016, 'leather', n=4)
        [bk(s, p, w, h_, d, m, y) for p, w, h_, d, m, y in (((.42, 0, .14), .24, .06, .30, 'b0', 24), ((.43, .06, .12), .22, .05, .28, 'b3', -6), ((-.40, 0, .24), .24, .06, .30, 'b4', 60))]; paper(s, (.10, 0, .40), yaw=30); paper(s, (-.10, .003, .44), yaw=-12); s.tube(bend([(-.16, .36, .02), (-.30, .20, .16), (-.42, .03, .02), (-.62, .03, .12), (-.72, .03, -.06)], 10), .05, 'wcoral', n=6, flat=(1, .4)); [s.tube([(.30 + .08 * k, .015, .46), (.36 + .08 * k, .015, .60)], .010, ('amber', 'red')[k], n=4) for k in (0, 1)]
    elif i == 1:
        y, x, z = 0, 0, 0
        for k in range(17):
            h_ = .055 + .045 * r.random(); w = .40 - .008 * k + .05 * r.random(); bk(s, (x, y, z), w * .74, h_, w, 'b%d' % (k % 7), r.uniform(-28, 28)); y += h_; x += .035 * math.sin(k * .55); z += .022 * math.cos(k * .8)
        candle(s, (x, y, z), .18, .035, 'brass'); [bk(s, (.36 * math.cos(a), 0, .36 * math.sin(a)), .24, .07, .32, 'b%d' % k, k * 57) for k, a in enumerate((.4, 2.3, 4.2))]; bk(s, (.36, .07, .16), .22, .05, .30, 'b5', 80)
    elif i == 2:
        [cushion(s, (x, y, z), .62, .22, .46, m, (a, b, 0)) for x, y, z, a, b, m in ((-.28, .12, -.12, 0, 14, 'wcoral'), (.30, .12, -.10, 0, -20, 'wsky'), (0, .30, -.16, -14, 4, 'wamber'), (.05, .10, .36, 6, 40, 'wpink'))]; n = 6
        for a in range(n):
            for b in range(4):
                f = lambda u, v: vec(-.62 + 1.2 * u, .10 + .13 * math.exp(-((u - .45) / .3) ** 2) + .05 * math.sin(u * 9 + v * 4) - .07 * v, .02 + .62 * v + .05 * math.sin(u * 6)); u0, u1, v0, v1 = a / n, (a + 1) / n, b / 4, (b + 1) / 4; quadz(s, [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)], ('wplum', 'wamber', 'wteal', 'wcoral', 'wcream')[(a * 2 + b * 3) % 5], (0, 1, .2))
    elif i == 3:
        for x, z, w, h_, d, m, q, y in ((-.24, 0, .56, .38, .44, 'tan', 'red', 12), (.34, .06, .42, .28, .40, 'blue', 'gold', -18), (-.18, 0, .36, .26, .32, 'plum', 'lime', 34), (.12, .42, .30, .20, .26, 'green', 'amber', 8)):
            b = .38 if (w, h_) == (.36, .26) else 0
            with s.at((x, b, z), (0, y, 0)):
                s.box((0, h_ / 2, 0), (w, h_, d), m, bevel=.012); s.box((0, h_ / 2, 0), (w * .13, h_ + .012, d + .012), q); s.box((0, h_ / 2, 0), (w + .012, h_ + .014, d * .13), q); [ball(s, (e * .055, h_ + .035, 0), (.06, .035, .03), q, 6, 4) for e in (-1, 1)]
    elif i == 4:
        s.lathe([(.17, 0), (.20, .05), (.17, .30), (.21, .55), (.19, .54)], 'pad', n=11, cap1='dark'); s.belt((0, .30, 0), .175, .175, .05, .012, 'gold', n=11)
        for k, (a, m) in enumerate(((.3, 'wred' if False else 'red'), (2.0, 'teal'), (3.6, 'plum'))):
            x, z = .08 * math.cos(a), .08 * math.sin(a); t = vec(x * 2.6, 1.02 + .06 * k, z * 2.6); s.tube([(x, .10, z), (vec(x, .1, z) + t) / 2, t], [(0, .02), (.6, .055), (1, .020)], m, n=6); s.tube(bend([t, t + vec(0, .10, 0), t + vec(.06, .15, 0), t + vec(.11, .09, 0)], 6), .014, 'woodt', n=5)
        s.tube([(-.02, .1, -.05), (-.12, 1.5, -.22)], .018, 'woodt', n=5); s.tube([(-.105, 1.32, -.195), (-.12, 1.50, -.22), (-.15, 1.86, -.28)], [(0, .03), (.35, .09), (1, .15)], 'amber', n=8); s.belt((-.112, 1.44, -.21), .075, .075, .05, .02, 'red', n=8)
    elif i == 5:
        s.lathe([(.15, 0), (.19, .36), (.20, .38), (.18, .37)], 'tan', n=11, cap1='char'); [s.belt((0, y, 0), .15 + y * .11, .15 + y * .11, .02, .012, 'wood', n=11) for y in (.08, .20, .32)]; [s.blob(p, .07, 'page', n=5, k=4, rot=(k * 40, k * 70, 0)) for k, p in enumerate(((.05, .40, .02), (-.06, .41, -.04), (.40, .06, .16), (-.36, .06, .24), (.16, .06, .44), (-.16, .06, -.34)))]
        for x, y, z, a, m in ((.52, .01, -.14, 30, 'white'), (-.50, .01, -.10, 160, 'sky'), (.30, .01, .50, 250, 'cream')):
            with s.at((x, y, z), (0, a, 0)):
                [quadz(s, [(0, .015, .16), (q * .10, .05, -.12), (0, .02, -.10)], m, (0, e, 0)) for q in (-1, 1) for e in (-1, 1)]; [quadz(s, [(0, .015, .16), (0, .02, -.10), (0, -.0, -.12)], m, (e, 0, 0)) for e in (-1, 1)]
    elif i == 6:
        with s.at((-.12, 0, -.05), (0, 30, 0)):      # a rocking dragon
            [s.tube(bend([(-.34, .10, q * .12), (0, .02, q * .12), (.34, .10, q * .12)], 6), .025, 'red', n=5) for q in (-1, 1)]; [s.tube([(x, .30, q * .08), (x * 1.15, .06, q * .12)], .03, 'green', n=5) for x in (-.16, .16) for q in (-1, 1)]; s.tube(bend([(-.42, .52, 0), (-.28, .34, 0), (0, .34, 0), (.20, .40, 0), (.28, .60, 0), (.36, .66, 0)], 10), [(0, .015), (.3, .10), (.55, .12), (.8, .08), (1, .06)], 'green', n=7); s.blob((.40, .66, 0), (.11, .065, .07), 'green', n=7, k=4); [s.spike((.33, .71, q * .04), (.24, .82, q * .06), .022, 'amber', n=4, steps=1) for q in (-1, 1)]; [s.blob((.42, .69, q * .055), .016, 'ink', n=5, k=3) for q in (-1, 1)]; [s.spike((-.10 + .1 * k, .42 + .01 * k, 0), (-.14 + .1 * k, .52, 0), .035, 'amber', n=4, steps=1) for k in range(4)]; s.box((.0, .455, 0), (.18, .04, .18), 'red', bevel=.012)
        ball(s, (.46, .12, .22), .12, 'coral', 10, 6); s.belt((.46, .12, .22), .121, .121, .04, .008, 'white', n=10); [s.box((x, y + .05, z), (.10, .10, .10), m, rot=(0, a, 0), bevel=.01) for x, y, z, a, m in ((.10, 0, .44, 20, 'blue'), (.22, 0, .46, -14, 'amber'), (.16, .10, .45, 40, 'red'), (-.42, 0, .36, 10, 'lime'))]
    elif i == 7:
        s.lathe([(.22, 0), (.26, .42), (.28, .45), (.25, .44)], 'tan', n=12, cap1='dark'); [s.belt((0, y, 0), .22 + y * .09, .22 + y * .09, .025, .012, 'wood', n=12) for y in (.10, .24, .38)]
        for k, (a, m, h_) in enumerate(((.2, 'wcoral', 1.3), (1.7, 'wteal', 1.05), (3.1, 'page', .85), (4.4, 'wamber', 1.45), (5.4, 'page', .95))):
            x, z = .12 * math.cos(a), .12 * math.sin(a); s.tube([(x, .06, z), (x * 2.2, h_, z * 2.2)], .06 if m != 'page' else .035, m, n=8); s.tube([(x * 1.85, h_ * .72, z * 1.85), (x * 1.93, h_ * .78, z * 1.93)], .068 if m != 'page' else .042, 'gold', n=8)
        s.tube([(.38, .07, -.5), (.42, .07, .5)], .075, 'wplum', n=9); s.tube([(.40, .07, -.05), (.40, .07, .05)], .083, 'gold', n=9)
    elif i == 8:
        s.box((0, .012, 0), (1.0, .024, .62), 'wteal', bevel=.006); s.box((0, .016, 0), (.86, .022, .50), 'wcream', bevel=.004)
        for x, z, a, m, c in ((-.28, .02, 8, 'leather', 0), (-.13, .04, -6, 'leather', 0), (.14, -.04, 14, 'red', 1), (.30, .08, 50, 'red', 1)):
            with s.at((x, .02, z), (0, a, 0)):
                s.blob((0, .045, .10), (.055, .05, .11), m, n=7, k=4); c or s.tube([(0, .04, -.02), (0, .30, -.03)], [(0, .055), (1, .068)], m, n=7, cap1='dark'); c and ball(s, (0, .09, .16), .028, 'white', 5, 3); s.box((0, .008, .07), (.10, .022, .26), 'dark')
        s.sheet(lambda u, v: vec(.42 + .42 * u, .04 + .12 * math.exp(-((u - .4) / .3) ** 2) * (1 - .4 * v) + .03 * math.sin(v * 9 + u * 6), -.34 + .62 * v), 6, 6, .02, 'wplum')
    else:
        s.box((0, .03, 0), (.66, .05, .46), 'plank'); [s.box((0, y, q * .22), (.66, .09, .03), 'plank') for y in (.10, .24) for q in (-1, 1)]; [s.box((q * .32, y, 0), (.03, .09, .44), 'plank') for y in (.10, .24) for q in (-1, 1)]; [s.box((q * .31, .17, e * .20), (.05, .32, .05), 'darky') for q in (-1, 1) for e in (-1, 1)]
        for k in range(6):
            x, z = -.20 + .20 * (k % 3), -.10 + .20 * (k // 3); m = ('green', 'amber', 'plum', 'blue', 'green', 'coral')[k]
            with s.at((x, .055, z)):
                s.lathe([(.06, 0), (.07, .04), (.07, .20), (.026, .28), (.026, .38), (.032, .40)], m, n=8)
        with s.at((.52, 0, .16)):
            s.lathe([(.10, 0), (.10, .03), (.085, .04)], 'iron', n=8, cap1='iron'); s.lathe([(.055, .04), (.075, .12), (.05, .20)], 'glow', n=7); s.lathe([(.08, .20), (.03, .27)], 'iron', n=8); s.ringtube((0, .30, 0), .04, .008, 'iron', n=8, k=3)


def frame(s, x, y, w, h, m='gold', z=.03, oval=False):
    if oval:
        s.ringtube((x, y, z), w / 2, .030, m, n=14, k=4, sy=h / w); s.slab([(w * .48 * math.cos(a), h * .48 * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]], .02, 'cream', c=(x, y, z - .015))
    else:
        s.box((x, y, z), (w, h, .05), m, bevel=.012); s.box((x, y, z + .022), (w - .09, h - .09, .02), 'cream')


def sketch(s, x, y, w, k, z=.066):
    """A little picture, cut from paper: 0 a hill and a moon, 1 a ship, 2 a face with ears, 3 a flower, 4 a tower, 5 a fish."""
    m = ('navy', 'sky', 'coral', 'lime', 'plum', 'teal')[k]; h = w; s.box((x, y, z - .012), (w, h, .01), m); f = lambda P, q, d=0.0: s.slab([(a * w, b * w) for a, b in P], .008, q, c=(x, y, z + d))
    if k == 0:
        f([(-.5, -.5), (.5, -.5), (.5, -.1), (.1, .05), (-.5, -.25)], 'teal'); s.blob((x + w * .15, y + w * .22, z), (w * .13, w * .13, .006), 'wax', n=8, k=3)
    elif k == 1:
        f([(-.5, -.5), (.5, -.5), (.5, -.2), (-.5, -.15)], 'blue'); f([(-.3, -.2), (.3, -.2), (.4, -.02), (-.36, -.02)], 'dark', .006); f([(-.05, .02), (-.05, .42), (.3, .08)], 'white', .006)
    elif k == 2:
        f([(-.25, -.45), (.25, -.45), (.3, .02), (.24, .38), (.1, .12), (-.1, .12), (-.24, .38), (-.3, .02)], 'tan', .004); [s.blob((x + q * w * .11, y - w * .06, z + .010), (w * .04, w * .05, .004), 'ink', n=5, k=3) for q in (-1, 1)]; s.blob((x, y - w * .2, z + .012), (w * .05, w * .035, .006), 'ink', n=5, k=3)
    elif k == 3:
        [s.blob((x + w * .2 * math.cos(a), y + w * .1 + w * .2 * math.sin(a), z + .002), (w * .11, w * .11, .005), 'pink', n=6, k=3) for a in np.linspace(0, TAU, 6)[:-1]]; s.blob((x, y + w * .1, z + .008), (w * .09, w * .09, .006), 'amber', n=6, k=3); f([(-.03, -.5), (.03, -.5), (.02, -.1), (-.02, -.1)], 'green')
    elif k == 4:
        f([(-.12, -.5), (.12, -.5), (.09, .1), (.2, .12), (0, .46), (-.2, .12), (-.09, .1)], 'char', .004); s.blob((x, y - w * .05, z + .010), (w * .04, w * .06, .004), 'glow', n=5, k=3)
    else:
        f([(-.36, 0), (-.05, .2), (.2, .04), (.4, .2), (.4, -.2), (.2, -.04), (-.05, -.2)], 'amber', .004); s.blob((x - w * .18, y + w * .05, z + .010), (w * .035, w * .035, .004), 'ink', n=5, k=3)


def pots(s, x, y, z, k, h=.24):
    """A thing for a shelf, by number."""
    k %= 9
    if k == 0:
        vial(s, (x, y, z), 'lime', .06, h)
    elif k == 1:
        with s.at((x, y, z)):
            s.lathe([(.05, 0), (.08, .05), (.075, .12)], 'coral', n=8, cap1='dark')
        clump(s, (x, y + .18, z), .10, n=6, b=4)
    elif k == 2:
        with s.at((x, y, z)):
            s.lathe([(.08, 0), (.05, .02), (.05, .04), (.085, .05)], 'gold', n=9)
        ball(s, (x, y + .15, z), .095, 'glow', 8, 5)
    elif k == 3:
        [bk(s, (x, y + .055 * j, z), .15, .052, .20, 'b%d' % ((j * 2 + 1) % 7), 90 + 12 * j) for j in range(3)]
    elif k == 4:
        candle(s, (x, y, z), h * .9, .035, 'brass')
    elif k == 5:
        with s.at((x, y, z)):
            s.blob((0, .09, 0), (.075, .09, .085), 'bone', n=7, k=4); [s.blob((q * .035, .10, .070), (.022, .026, .02), 'ink', n=5, k=3) for q in (-1, 1)]; [s.spike((q * .05, .15, 0), (q * .13, .24, 0), .02, 'bone', n=4, steps=1) for q in (-1, 1)]
    elif k == 6:
        s.box((x, y + .07, z), (.16, .14, .11), 'wood', bevel=.01); s.box((x, y + .15, z), (.17, .04, .12), 'gold', bevel=.01)
    elif k == 7:
        with s.at((x, y, z)):
            s.lathe([(.06, 0), (.06, .02), (.012, .10), (.06, .18), (.06, .20)], 'crystal', n=8); [s.lathe([(.07, yy), (.07, yy + .015)], 'gold', n=8) for yy in (-.002, .20)]
    else:
        with s.at((x, y, z)):
            s.lathe([(.075, 0), (.085, .02), (.085, .16), (.05, .19), (.055, .22)], 'sky', n=8, cap1='tan')
        ball(s, (x, y + .09, z + .062), .035, 'glow', 6, 4)


@prop(F, 64, n=10, ground=None)
def WallBit(s, i):
    """Something for a bare wall, 2.2 across, its middle at y 0: 0 and 8 shelves, 1 a crowd of little pictures, 2 cloaks on pegs, 3 candles and globes, 4 pans and herbs, 5 a notice board, 6 clocks that disagree, 7 wands and a chart, 9 masks and a garland. Slots Paint, Glow, Crystal."""
    stuff(s); r = np.random.default_rng(i + 80)
    if i in (0, 3, 8):
        for y, w in (((-.42, 2.0), (.24, 1.5)) if i != 3 else ((-.30, 2.1), (.36, 1.4))):
            s.box((0, y - .03, .15), (w, .055, .30), 'wood', bevel=.012); [s.slab([(0, 0), (.26, 0), (.20, -.05), (.05, -.24), (0, -.26)], .04, 'darky', c=(q * (w / 2 - .2), y - .06, .01), rot=(0, -90, 0)) for q in (-1, 1)]; n = int(w / .24)
            for k in range(n):
                x = -w / 2 + .14 + (w - .28) * k / (n - 1); pots(s, x, y, .15, (4 if k % 2 == 0 else (2, 7)[k // 2 % 2]) if i == 3 else (k * 4 + i + int(y > 0) * 3) % 9 if i == 0 else 8 if k % 3 else (k + 1) % 9)
        i == 0 and s.tube(bend([(-.72, .22, .28), (-.82, -.05, .30), (-.74, -.30, .30)], 5), .025, 'leaf', n=4)
    elif i == 1:
        for x, y, w, h, k, m, o in ((-.72, .10, .52, .66, 2, 'gold', 0), (-.12, .34, .46, .46, 0, 'dark', 0), (-.18, -.24, .58, .46, 1, 'gold', 0), (.42, -.18, .40, .40, 3, 'red', 0), (.40, .34, .36, .46, 4, 'gold', 1), (.88, .12, .42, .56, 2, 'dark', 0), (.86, -.40, .34, .30, 5, 'gold', 0), (-.80, -.46, .36, .30, 5, 'dark', 0)):
            frame(s, x, y, w, h, m, oval=bool(o)); sketch(s, x, y, min(w, h) * .70, k, .074)
    elif i == 2:
        s.box((0, .62, .03), (2.2, .16, .06), 'wood', bevel=.015); [s.tube([(x, .62, .05), (x, .60, .16), (x, .66, .18)], .020, 'brass', n=5) for x in np.linspace(-.95, .95, 6)]
        for x, m, w, h in ((-.95, 'wplum', .50, 1.25), (-.57, 'wteal', .44, 1.05), (.19, 'pad', .54, 1.30), (.95, 'wnavy', .46, 1.10)):
            s.sheet(lambda u, v, x=x, w=w, h=h: vec(x + (u - .5) * w * (.18 + .82 * min(1, v * 1.6)), .62 - h * v, .15 + .06 * math.sin(u * math.pi) + .035 * math.sin(u * 16 + x * 9) * v), 9, 5, .02, m); s.ringtube((x, .60, .17), .05, .012, 'gold', n=7, k=3)
        s.tube(bend([(-.19, .62, .17), (-.27, .2, .16), (-.24, -.35, .15)], 5), .055, 'wcoral', n=6, flat=(1, .4)); s.tube(bend([(-.19, .62, .17), (-.10, .1, .16), (-.13, -.15, .15)], 5), .055, 'wcoral', n=6, flat=(1, .4)); s.lathe([(0, 0)], 'dark') if False else None
        with s.at((.57, .56, .20), (24, 0, 8)):
            s.lathe([(.26, 0), (.27, .02), (.13, .03), (.10, .22), (.05, .40), (.0, .56)], 'plum', n=10); s.belt((0, .06, 0), .135, .135, .05, .012, 'gold', n=10); s.slab(star5(.05, 5, .45), .02, 'gold', c=(0, .20, .115))
    elif i == 4:
        s.tube([(-1.05, .5, .16), (1.05, .5, .16)], .025, 'iron', n=6); [s.tube([(q * 1.0, .5, .16), (q * 1.0, .6, 0)], .02, 'iron', n=4) for q in (-1, 1)]
        for k, x in enumerate((-.86, -.48, -.12)):
            q = .20 - .035 * k; s.tube([(x, .48, .16), (x, .20, .15)], .014, 'iron', n=4)
            with s.at((x, .20 - q, .14), (90, 0, 0)):
                s.lathe([(q * .9, -.03), (q, .03), (q * .92, .03), (q * .8, -.01)], ('brass', 'coral', 'iron')[k], n=11, cap0=('brass', 'coral', 'iron')[k], cap1=('iron', 'brass', 'char')[k])
        for k, (x, m) in enumerate(((.20, 'green'), (.44, 'plum'), (.90, 'lime'))):
            s.tube([(x, .5, .16), (x, .32, .16)], .008, 'rope', n=3); [s.tube([(x, .33, .16), (x + .10 * math.cos(a), -.02 - .05 * (j % 2), .16 + .08 * math.sin(a))], [(0, .012), (.5, .045), (1, .004)], m, n=4) for j, a in enumerate(np.linspace(0, TAU, 6)[:-1])]
        s.tube([(.66, .5, .16), (.68, -.12, .16)], .010, 'rope', n=3); [ball(s, (.67 + .05 * (-1) ** k, .36 - .085 * k, .17), (.055, .05, .05), 'white', 6, 4) for k in range(6)]
        s.box((0, -.42, .13), (1.9, .05, .26), 'wood', bevel=.01); [pots(s, -.8 + .32 * k, -.395, .13, (k * 2 + 1) % 9) for k in range(6)]
    elif i == 5:
        s.box((0, 0, .03), (2.1, 1.3, .05), 'dark', bevel=.012); s.box((0, 0, .055), (1.96, 1.16, .02), 'tan')
        for k in range(13):
            x, y, w, h = -.82 + .27 * (k % 7) + r.uniform(-.04, .04), (.30, -.26)[k // 7] + r.uniform(-.09, .09), r.uniform(.17, .25), r.uniform(.22, .32); a = r.uniform(-14, 14)
            with s.at((x, y, .072 + .003 * k), (0, 0, a)):
                quadz(s, [(-w / 2, -h / 2, .02), (w / 2, -h / 2, .02), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], ('page', 'white', 'sky', 'cream', 'pink')[k % 5], (0, 0, 1)); s.blob((0, h * .40, .012), .018, ('red', 'blue', 'amber')[k % 3], n=5, k=3); [s.box((0, h * .2 - .05 * j, .016 + .003 * j), (w * .7, .012, .004), 'char') for j in range(3)] if k % 3 else s.slab(star5(.05, 5, .45), .006, 'coral', c=(0, 0, .012))
        s.tube([(-.8, .36, .11), (-.25, -.20, .11), (.3, .34, .11), (.84, -.22, .11)], .006, 'red', n=3)
    elif i == 6:
        for x, y, q, m, t in ((-.62, .12, .36, 'gold', 40), (.05, .30, .26, 'wood', 200), (.10, -.34, .30, 'red', 130), (.72, .10, .34, 'teal', 300), (-.95, -.50, .17, 'brass', 80), (.66, -.52, .19, 'plum', 10)):
            s.tube([(x, y, .0), (x, y, .10)], q, m, n=16); s.tube([(x, y, .10), (x, y, .108)], q * .86, 'white', n=16); [s.box((x + q * .70 * math.sin(a), y + q * .70 * math.cos(a), .115), (q * .06, q * .15, .006), 'ink', rot=(0, 0, -math.degrees(a))) for a in np.linspace(0, TAU, 9)[:-1]]
            for a, l_, w in ((t, .42, .09), (t * 7 % 360, .64, .05)):
                b = math.radians(a); s.tube([(x, y, .122), (x + q * l_ * math.sin(b), y + q * l_ * math.cos(b), .122)], q * w * .6, 'ink', n=4, flat=(1, .3))
            s.slab(star5(q * .30, 5, .45), .03, m, c=(x, y + q * 1.12, .06))
        s.tube([(-.62, -.24, .06), (-.55, -.62, .06)], .012, 'gold', n=4); ball(s, (-.55, -.66, .06), (.09, .09, .03), 'gold', 9, 4)
    elif i == 7:
        frame(s, -.42, .02, 1.2, 1.1, 'dark'); s.box((-.42, .02, .062), (1.08, .98, .02), 'navy'); P = [(-.80, .30), (-.55, .38), (-.36, .12), (-.10, .20), (-.02, -.16), (-.42, -.24), (-.70, -.10)]; [s.slab(star5(.05 + .015 * (k % 3), 5, .45), .012, 'glow', c=(x, y, .08)) for k, (x, y) in enumerate(P)]; [s.tube([(*a, .078), (*b, .078)], .005, 'sky', n=3) for a, b in zip(P, P[1:] + P[2:3])]
        s.box((.68, 0, .03), (.62, 1.1, .05), 'wood', bevel=.015)
        for k in range(5):
            y = .40 - .20 * k; s.tube([(.42, y, .085), (.70, y + .015, .085), (.96, y, .085)], [(0, .024), (.35, .018), (1, .008)], ('dark', 'cream', 'plum', 'tan', 'teal')[k], n=6); ball(s, (.98, y, .085), .022, 'glow', 6, 4); s.belt((0, 0, 0), .01, .01, .01, .01, 'gold', n=4) if False else [s.tube([(x, y - .035, .055), (x, y - .035, .10), (x, y + .02, .115)], .010, 'brass', n=4) for x in (.50, .86)]
    else:
        s.tube(bend([(-1.05, .52, .04), (-.5, .26, .10), (0, .18, .10), (.5, .26, .10), (1.05, .52, .04)], 10), .012, 'rope', n=3)
        for k, u in enumerate(np.linspace(-.92, .92, 9)):
            y = .18 + .34 * (u / 1.05) ** 2 - .02; s.slab([(-.09, 0), (.09, 0), (0, -.20)], .012, ('coral', 'amber', 'lime', 'sky', 'plum')[k % 5], c=(u, y, .10))
        for x, k in ((-.62, 0), (0, 1), (.62, 2)):
            m = ('coral', 'sky', 'amber')[k]; s.blob((x, -.32, .07), (.23, .28, .11), m, n=9, k=5); [s.blob((x + q * .09, -.27, .165), (.045, .03, .02), 'ink', n=6, k=3) for q in (-1, 1)]; s.spike((x, -.33, .17), (x, -.40, .30 if k else .42), .045, m if k else 'gold', n=5, steps=1); [s.spike((x + q * .13, -.10, .06), (x + q * (.22 if k != 1 else .16), .10 if k != 2 else .02, .04), .07, m, n=5, steps=2) for q in (-1, 1)]; s.tube(bend([(x - .09, -.45, .15), (x, -.49, .16), (x + .09, -.45, .15)], 4), .014, 'red', n=4); s.slab(star5(.05, 5, .45), .015, 'gold', c=(x, -.14, .165))


@prop(F, 64, n=7, ground=None)
def Hang(s, i):
    """What hangs from a ceiling, 1.6 across, from y 0 down: 0 stars, 1 paper lanterns, 2 herbs and flowers drying, 3 moon and planets, 4 trailing plants, 5 a shoal of paper fish, 6 a paper dragon. Slots Glow, Paint."""
    stuff(s)
    if i in (0, 3, 5):
        s.ringtube((0, -.35, 0), .55, .020, 'gold' if i != 5 else 'woodt', n=14, k=4, rot=(90, 0, 0)); [s.tube([(0, 0, 0), (.55 * math.cos(a), -.35, .55 * math.sin(a))], .006, 'rope', n=3) for a in (0, TAU / 3, 2 * TAU / 3)]
        for k in range(8):
            a = k * TAU / 7; q = .55 if k < 7 else 0; l = .35 + .28 * ((k * 3) % 5) / 2; x, z = q * math.cos(a), q * math.sin(a); y = -.35 - l; s.tube([(x, -.35, z), (x, y, z)], .004, 'rope', n=3)
            with s.at((x, y - .08, z), (0, k * 50, 0)):
                if i == 0:
                    s.slab(star5(.12 + .03 * (k % 3), 5, .45), .045, ('glow', 'gold')[k % 2], bulge=.02)
                elif i == 3:
                    k == 7 and s.slab(crescent(.26), .07, 'glow'); k != 7 and s.blob((0, 0, 0), .08 + .03 * (k % 3), ('coral', 'sky', 'amber', 'teal', 'pink', 'plum', 'lime')[k], n=8, k=5); k % 3 == 1 and s.ringtube((0, 0, 0), .19, .012, 'gold', n=12, k=3, rot=(70, 0, 0))
                else:
                    m = ('coral', 'sky', 'amber', 'teal')[k % 4]; s.blob((0, 0, 0), (.18, .10, .045), m, n=8, k=4); [quadz(s, [(-.14, 0, 0), (-.30, .10, .02), (-.27, 0, 0), (-.30, -.10, -.02)], m, (0, 0, e)) for e in (-1, 1)]; [s.blob((.11, .02, e * .04), .016, 'ink', n=5, k=3) for e in (-1, 1)]; [quadz(s, [(-.04, .08, 0), (.04, .09, 0), (-.08, .18, 0)], 'white', (0, 0, e)) for e in (-1, 1)]
    elif i == 1:
        for x, z, y, q, m in ((-.42, .1, -1.0, .30, 'coral'), (.36, -.2, -.6, .24, 'amber'), (.25, .38, -1.4, .20, 'sky')):
            s.tube([(x * .3, 0, z * .3), (x, y + q, z)], .006, 'rope', n=3)
            with s.at((x, y, z)):
                R = [(.08, -q)] + [(q * math.sqrt(max(0, 1 - (h / q) ** 2)) + (.012 if k % 2 else 0), h) for k, h in enumerate(np.linspace(-q * .92, q * .92, 9))] + [(.08, q)]; s.lathe(R, 'glow' if m == 'amber' else m, n=11); [s.lathe([(.09, h), (.09, h + .04)], 'gold', n=8) for h in (-q - .02, q - .02)]; s.tube([(0, -q, 0), (0, -q - .22, 0)], .012, 'red', n=4)
    elif i == 2:
        [s.box((x, -.55, 0), (.05, .05, 1.0), 'wood') for x in (-.7, .7)]; [s.tube([(-.72, -.55, z), (.72, -.55, z)], .020, 'woodt', n=5) for z in (-.38, 0, .38)]; [s.tube([(q * .7, -.53, e * .4), (0, 0, 0)], .008, 'rope', n=3) for q in (-1, 1) for e in (-1, 1)]
        for k in range(11):
            x, z = -.60 + .30 * (k % 5) + .06 * (k // 5), (-.38, 0, .38)[k % 3]; m = ('green', 'plum', 'lime', 'pink', 'amber')[k % 5]; [s.tube([(x, -.56, z), (x + .09 * math.cos(a), -.90 - .06 * (j % 2), z + .09 * math.sin(a))], [(0, .010), (.55, .040), (1, .004)], m, n=4) for j, a in enumerate(np.linspace(0, TAU, 5)[:-1])]; s.belt((x, -.63, z), .025, .025, .03, .008, 'rope', n=6)
    elif i == 4:
        for x, z, y, k in ((-.4, .1, -1.0, 0), (.38, .22, -.65, 1), (.1, -.4, -1.35, 2)):
            [s.tube([(x * .2, 0, z * .2), (x + .15 * math.cos(a), y + .12, z + .15 * math.sin(a))], .006, 'rope', n=3) for a in (0, 2.1, 4.2)]
            with s.at((x, y, z)):
                s.lathe([(.07, -.10), (.14, 0), (.15, .12)], ('coral', 'cream', 'teal')[k], n=9, cap1='dark')
            clump(s, (x, y + .20, z), .20, n=8, b=4); [s.tube(bend([(x + .12 * math.cos(a), y + .14, z + .12 * math.sin(a)), (x + .26 * math.cos(a), y - .05, z + .26 * math.sin(a)), (x + .24 * math.cos(a), y - .45 - .12 * j, z + .24 * math.sin(a))], 5), [(0, .02), (.7, .045), (1, .006)], 'leaf', n=4) for j, a in enumerate((.4, 1.9, 3.4, 5.0))]
    else:
        P = [(-.95, -.95, 0), (-.7, -.75, .12), (-.4, -.95, .05), (-.1, -.78, -.1), (.2, -.9, -.02), (.5, -.72, .08), (.78, -.78, 0)]; [s.blob(bend(P, 12)[k], (.115 - .004 * abs(k - 8), .10, .10 - .003 * abs(k - 8)), ('coral', 'amber')[k % 2], n=8, k=4) for k in range(len(bend(P, 12)))]
        with s.at((.95, -.76, 0)):
            s.blob((0, 0, 0), (.20, .13, .13), 'coral', n=8, k=4); s.blob((.17, -.04, 0), (.11, .07, .09), 'amber', n=7, k=4); [s.spike((-.06, .10, q * .06), (-.20, .27, q * .10), .035, 'gold', n=5, steps=2) for q in (-1, 1)]; [s.blob((.09, .07, q * .10), .030, 'glow', n=6, k=4) for q in (-1, 1)]; [s.tube(bend([(.24, -.03, q * .06), (.36, .04, q * .14), (.44, -.04, q * .16)], 5), .008, 'gold', n=3) for q in (-1, 1)]
        for q in (-1, 1):
            for e in (-1, 1):
                quadz(s, [(.28, -.80, q * .06), (.05, -.45, q * .62), (-.10, -.62, q * .66), (-.14, -.72, q * .44), (-.24, -.80, q * .40), (-.10, -.86, q * .08)], 'red', (0, e, 0))
        [s.tube([(x, 0, 0), (x, -.68, 0)], .005, 'rope', n=3) for x in (-.6, .1, .8)]; s.spike((-.95, -.95, 0), (-1.25, -.85, .05), .07, 'gold', n=5, steps=2)


@prop(F, 64)
def Swag(s):
    """A pair of curtains drawn apart under a gilt pelmet, for the bare wall between two pillars: 3.5 wide, 5.4 high, tassels, a star. Slot Fabric."""
    stuff(s)
    for q in (-1, 1):
        def drape(u, v, q=q):
            a = math.exp(-((v - .58) / .16) ** 2); w = 1.50 * (1 - .66 * a) * (1 if v < .58 else 1 - .25 * (v - .58)); return vec(q * (1.70 - w * u), 5.15 - 5.10 * v, .16 + .07 * math.sin(u * 26 + 2 * v))
        s.sheet(drape, 14, 9, .03, 'cloth'); s.belt((q * 1.45, 2.2, .16), .30, .13, .12, .03, 'gold', n=9); s.spike((q * 1.28, 2.12, .26), (q * 1.26, 1.62, .27), .08, 'gold', n=6, steps=2)
    s.sheet(lambda u, v: vec((u - .5) * 3.3, 5.12 - (.48 + .30 * abs(math.sin(u * math.pi * 3))) * v, .24 + .05 * math.sin(u * 52)), 26, 2, .03, 'cloth'); s.box((0, 5.20, .20), (3.66, .22, .40), 'gold', bevel=.04); s.slab(star5(.30, 5, .45), .10, 'gold', c=(0, 5.34, .40)); [ball(s, (q * 1.83, 5.22, .24), .14, 'gold', 7, 4) for q in (-1, 1)]


@prop(F, 64)
def Nook(s):
    """A bed built into a wall, to read in: 3.0 wide, 2.7 high, 1.2 deep, an arch with curtains, a shelf of books and a lamp inside, cushions, a drawer or two under. Sit at .58. Slots Paint, Fabric, Glow, tile Paper."""
    stuff(s); P = arch_pts(0, 2.3, .55, 1.9, 'round', 9); O = [(-1.5, 0), (1.5, 0), (1.5, 2.5), (1.2, 2.78), (-1.2, 2.78), (-1.5, 2.5)]
    quadz(s, [(-1.3, .5, .10), (1.3, .5, .10), (1.3, 2.6, .10), (-1.3, 2.6, .10)], 'tpaper', (0, 0, 1)); [quadz(s, [(q * 1.28, .5, .10), (q * 1.28, .5, 1.1), (q * 1.28, 2.6, 1.1), (q * 1.28, 2.6, .10)], 'tpaper', (-q, 0, 0)) for q in (-1, 1)]; quadz(s, [(-1.3, 2.58, .10), (1.3, 2.58, .10), (1.3, 2.58, 1.1), (-1.3, 2.58, 1.1)], 'darky', (0, -1, 0))
    s.box((0, .25, .58), (3.0, .50, 1.14), 'plank', bevel=.02); [s.box((q * .72, .25, 1.17), (1.2, .32, .04), 'wood', bevel=.01) for q in (-1, 1)]; [ball(s, (q * .72, .27, 1.21), .035, 'gold', 6, 4) for q in (-1, 1)]; cushion(s, (0, .55, .58), 2.5, .20, 1.0, 'pad')
    for q in (-1, 1):
        s.box((q * 1.40, 1.55, 1.08), (.22, 2.2, .16), 'wood', bevel=.02); s.slab([(0, 0), (.72, 0), (.60, -.10), (.30, -.24), (.10, -.55), (0, -1.0)], .12, 'wood', c=(q * 1.30, 2.62, 1.08), rot=(0, 0 if q < 0 else 180, 0)); s.sheet(lambda u, v, q=q: vec(q * (1.28 - (.46 - .22 * math.exp(-((v - .6) / .2) ** 2)) * u), 2.45 - 1.85 * v, 1.0 + .04 * math.sin(u * 20)), 7, 5, .02, 'cloth'); s.belt((q * 1.17, 1.34, 1.0), .14, .07, .07, .02, 'gold', n=8); cushion(s, (q * .95, .84, .40), .56, .52, .20, ('wamber', 'wcoral')[q > 0], (-16, -q * 30, 0))
    s.box((0, 2.72, 1.05), (3.1, .20, .26), 'wood', bevel=.03); s.slab(crescent(.20), .06, 'gold', c=(0, 2.72, 1.20)); s.box((0, 1.92, .24), (1.7, .04, .26), 'wood'); shelf(s, -.78, .30, 1.94, .34, .20, .20, .34, 5); pots(s, .56, 1.94, .24, 1); s.tube([(0, 2.58, .6), (0, 2.36, .6)], .01, 'brass', n=4); s.gem((0, 2.20, .6), .10, .32, 'glow', n=7)


@prop(F, 64, n=2)
def Divider(s, i):
    """Something to break up a room, 2.6 long, seen from both sides: 0 a low bookcase with plants and lamps along its top (1.3 high), 1 a folding screen painted with a moon over hills (2.0 high). Slots Paint, Glow."""
    stuff(s)
    if i == 0:
        s.box((0, .06, 0), (2.6, .12, .56), 'dark', bevel=.02); s.box((0, 1.16, 0), (2.7, .07, .62), 'wood', bevel=.02); s.box((0, .62, 0), (2.5, 1.0, .03), 'dark'); [s.box((x, .62, 0), (.06, 1.06, .54), 'wood') for x in (-1.27, -.42, .42, 1.27)]; s.box((0, .64, 0), (2.5, .04, .52), 'wood')
        for e in (-1, 1):
            with s.at((0, 0, 0), (0, 0 if e > 0 else 180, 0)):
                [shelf(s, x + .05, x + .79, y, .22, .17, .26, .42, 20 + 7 * e + k + int(y * 9)) for k, x in enumerate((-1.27, -.42, .42)) for y in (.12, .66)]
        [pots(s, x, 1.195, z, k) for x, z, k in ((-1.05, .05, 1), (-.66, -.08, 3), (-.30, .06, 5), (.02, 0, 2), (.34, .10, 4), (.62, -.05, 7), (1.02, .04, 1))]
    else:
        X = [(-1.3, 0), (-.46, .28), (.44, -.04), (1.28, .26)]
        for k, ((x0, z0), (x1, z1)) in enumerate(zip(X, X[1:])):
            a = math.degrees(math.atan2(-(z1 - z0), x1 - x0)); w = math.hypot(x1 - x0, z1 - z0)
            with s.at(((x0 + x1) / 2, 0, (z0 + z1) / 2), (0, a, 0)):
                s.box((0, 1.02, 0), (w - .10, 1.72, .03), 'wnavy'); [s.box((q * (w / 2 - .03), 1.02, 0), (.06, 2.0, .06), 'dark', bevel=.01) for q in (-1, 1)]; [s.box((0, y, 0), (w - .06, .08, .06), 'dark', bevel=.01) for y in (.14, 1.90)]
                for e in (-1, 1):
                    P = [(-w * .45, .2), (w * .45, .2), (w * .45, .62 + .14 * (k == 1)), (0, .82 - .16 * (k == 1)), (-w * .45, .60)]; s.slab(P if e > 0 else [(-a_, b_) for a_, b_ in P], .008, 'teal', c=(0, 0, e * .022), rot=(0, 0 if e > 0 else 180, 0)); k == 1 and s.blob((.05, 1.42, e * .02), (.22, .22, .008), 'glow', n=12, k=3); [s.slab(star5(.035, 5, .45), .008, 'gold', c=(-.25 + .17 * j, 1.05 + .23 * ((j * 2 + k) % 3), e * .022)) for j in range(4)]


@prop(F, 64)
def LampTall(s):
    """A standing lamp with a fringed shade, 1.9 high, on a heron's leg. Slots Fabric, Glow."""
    stuff(s); [s.tube([(0, .10, 0), (.24 * math.cos(a), .02, .24 * math.sin(a))], [.035, .02], 'gold', n=5) for a in (0, 2.1, 4.2)]; s.tube(bend([(0, .08, 0), (.03, .7, .02), (-.02, .95, 0), (0, 1.55, 0)], 7), [(0, .035), (.5, .028), (.58, .045), (1, .022)], 'gold', n=6); s.lathe([(.32, 1.42), (.30, 1.48), (.17, 1.80), (.12, 1.88)], 'cloth', n=12, cap0='glow', cap1='gold'); [s.spike((.32 * math.cos(a), 1.43, .32 * math.sin(a)), (.33 * math.cos(a), 1.30, .33 * math.sin(a)), .035, 'gold', n=4, steps=1) for a in np.linspace(0, TAU, 13)[:-1]]


@prop(F, 64, n=2)
def PlantTall(s, i):
    """A plant as tall as you in a pot: 0 a palm, 1 a fern tree with lanterns of its own. Slots Leaf, Pot, Glow."""
    stuff(s)
    with s.at((0, 0, 0)):
        s.lathe([(.24, 0), (.34, .12), (.36, .38), (.40, .42), (.38, .50), (.33, .48)], 'cap' if False else 'pad', n=11, cap1='dark'); s.belt((0, .26, 0), .355, .355, .07, .015, 'gold', n=11)
    if i == 0:
        s.tube(bend([(0, .45, 0), (.08, .9, .02), (.03, 1.35, 0)], 6), [(0, .09), (1, .06)], 'bark', n=7)
        for k in range(9):
            a = k * 2.4; q = .9 + .15 * (k % 3); h = 1.35 + .75 * (1 - k / 12); P = bend([(.03, 1.32, 0), (q * .5 * math.cos(a), h, q * .5 * math.sin(a)), (q * math.cos(a), h - .55 + .25 * (k % 2), q * math.sin(a))], 5); s.tube(P, [(0, .02), (.35, .13), (.75, .10), (1, .004)], 'leaf', n=4, flat=(1.3, .16))
    else:
        s.tube(bend([(0, .45, 0), (-.08, 1.0, .02), (.04, 1.6, 0)], 6), [(0, .08), (1, .05)], 'bark', n=6)
        for k in range(8):
            a = k * TAU / 8; clump(s, (.32 * math.cos(a), 1.62 + .22 * (k % 2), .32 * math.sin(a)), .26, n=7, b=4)
        clump(s, (.03, 2.05, 0), .34, n=8, b=5); [(s.tube([(.42 * math.cos(a), 1.5, .42 * math.sin(a)), (.44 * math.cos(a), 1.22, .44 * math.sin(a))], .006, 'rope', n=3), s.gem((.44 * math.cos(a), 1.14, .44 * math.sin(a)), .055, .18, 'glow', n=6)) for a in (.3, 1.9, 3.5, 5.0)]


@prop(F, 64)
def SideTab(s):
    """A little table by a chair: a lamp, a book, a cup, .7 high. Slots Paint, Glow."""
    stuff(s); s.lathe([(.26, .66), (.28, .69), (.26, .72)], 'wood', n=12, cap1='wood'); s.tube([(0, .05, 0), (0, .67, 0)], [(0, .05), (.3, .03), (.6, .045), (1, .06)], 'darkt', n=7); [leg(s, (0, .20, 0), (.22 * math.cos(a), 0, .22 * math.sin(a)), .025) for a in (.5, 2.6, 4.7)]
    with s.at((-.08, .72, -.06)):
        s.lathe([(.06, 0), (.03, .03), (.045, .10), (.02, .18)], 'pad', n=8); s.lathe([(.13, .17), (.07, .32)], 'wcream', n=10, cap0='glow', cap1='gold')
    bk(s, (.10, .72, .08), .13, .04, .18, 'b1', 24); mug(s, (.13, .72, -.12), 'pad', .035, .08, 'dark')


# ------------------------------------------------------------------ the magic of the place: things that move by themselves (the game does the moving)
def two(s, pts, m):
    """One leaf of something thin, seen from both sides."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); quadz(s, pts, m, n); quadz(s, pts, m, -n)


@prop(F, 64, n=3, ground=None)
def Moth(s, i):
    """A candle that has grown wings of its own wax and goes where the light's wanted: .5 across, its flame at y .2. Three sorts of wing. Slot Glow."""
    stuff(s); m, t = (('cream', 'amber'), ('sky', 'white'), ('pink', 'plum'))[i]; s.tube([(0, -.16, 0), (.004, 0, 0), (0, .12, 0)], [.045, .038, .034], 'wax', n=7); s.tube([(.034, .12, .01), (.038, -.02, .012)], [.012, .018], 'wax', n=4); s.tube([(0, .12, 0), (0, .17, 0), (.012, .27, 0)], [(0, .014), (.4, .032), (1, .001)], 'glow', n=6); [s.tube(bend([(q * .012, .06, .034), (q * .05, .12, .08), (q * .09, .13, .10)], 4), .005, 'dark', n=3) for q in (-1, 1)]
    for q in (-1, 1):
        two(s, [(q * .03, .05, 0), (q * .14, .20, -.02), (q * .27, .22, -.05), (q * .30, .11, -.05), (q * .20, .02, -.02)], m); two(s, [(q * .03, .02, 0), (q * .18, .0, -.02), (q * .22, -.11, -.05), (q * .12, -.17, -.04), (q * .04, -.08, 0)], m); [s.blob((q * x, y, -.035), (r, r, .010), t, n=6, k=3) for x, y, r in ((.23, .15, .035), (.15, -.08, .026))]


@prop(F, 64, n=7, ground=None)
def Sprite(s, i):
    """A school's own small spirits, .5 tall, always about when there's a lesson on: 0 a coal with a flame for hair, 1 a snowflake in a scarf, 2 a cross little thundercloud, 3 a seed with a sprout, 4 a ghost of a fox, 5 a mask on ribbon legs, 6 a coin, sun one side and moon the other. Slot Glow."""
    stuff(s); eyes = lambda x, y, z, r=.03, m='ink': [s.blob((q * x, y, z), (r, r * 1.3, r * .5), m, n=6, k=4) for q in (-1, 1)]
    if i == 0:
        s.blob((0, 0, 0), .15, 'coal', n=8, k=5, crease=30); s.belt((0, -.02, 0), .148, .148, .03, .008, 'ember', n=8, tilt=(0, 0, 14)) if False else None; [s.tube([(x, .10, z), (x * 1.3, .26, z), (x * .6 + .03, .40 - abs(x), z)], [(0, .06), (.45, .055), (1, .002)], 'glow', n=5) for x, z in ((0, 0), (-.08, .02), (.08, -.02), (0, -.07))]; eyes(.055, .02, .132, .028, 'glow'); [s.tube([(q * .14, -.02, 0), (q * .24, .06 + .04 * (q > 0), .03)], [.02, .03], 'coal', n=5) for q in (-1, 1)]
    elif i == 1:
        [(s.tube([(0, 0, 0), (.24 * math.sin(a), .24 * math.cos(a), 0)], [.03, .018], 'white', n=5), [s.tube([(.15 * math.sin(a), .15 * math.cos(a), 0), (.15 * math.sin(a) + .09 * math.sin(a + q), .15 * math.cos(a) + .09 * math.cos(a + q), 0)], [.018, .010], 'sky', n=4) for q in (-.9, .9)]) for a in np.linspace(0, TAU, 7)[:-1]]; s.blob((0, 0, .02), (.12, .12, .07), 'glow', n=9, k=5); eyes(.045, .02, .088, .020); s.tube([(-.10, -.10, .05), (0, -.13, .09), (.10, -.10, .05)], .028, 'red', n=5); s.tube([(.07, -.11, .08), (.10, -.26, .06)], [.026, .034], 'red', n=5, flat=(1.2, .5))
    elif i == 2:
        [s.blob(p, r, m, n=8, k=5) for p, r, m in (((0, 0, 0), .15, 'plum'), ((-.15, -.02, 0), .10, 'plum'), ((.15, -.03, .01), .11, 'plum'), ((.06, .11, -.02), .10, 'pink'), ((-.07, .09, .0), .10, 'plum'))]; eyes(.055, .0, .140, .026, 'glow'); [s.tube([(q * .10, .065, .135), (q * .03, .035, .15)], .012, 'char', n=4) for q in (-1, 1)]; [s.slab([(0, 0), (.05, 0), (.02, -.09), (.06, -.09), (-.02, -.24), (.0, -.12), (-.04, -.12)], .02, 'glow', c=(x, -.12, 0), rot=(0, 30 * k, 0)) for k, x in enumerate((-.10, .08))]
    elif i == 3:
        s.blob((0, 0, 0), (.13, .16, .13), 'tan', n=8, k=5); s.lathe([(.135, .04), (.10, .12), (.0, .18)], 'dark', n=8); s.tube(bend([(0, .16, 0), (.02, .24, 0), (.0, .30, .01)], 4), .014, 'green', n=4); [two(s, [(0, .29, 0), (q * .08, .38, .03), (q * .19, .36, .01), (q * .10, .29, -.02)], 'lime') for q in (-1, 1)]; eyes(.05, -.01, .115, .022); [s.blob((q * .075, -.055, .105), (.022, .014, .01), 'pink', n=5, k=3) for q in (-1, 1)]; [s.tube([(q * .05, -.14, 0), (q * .06, -.22, .02)], [.02, .028], 'dark', n=5) for q in (-1, 1)]
    elif i == 4:
        s.tube(bend([(0, .08, .02), (0, -.06, -.02), (.05, -.20, -.10), (-.04, -.30, -.22), (.05, -.34, -.34)], 9), [(0, .10), (.3, .12), (.7, .07), (1, .002)], 'white', n=8); s.blob((0, .12, .06), (.12, .10, .11), 'white', n=8, k=5); s.spike((0, .09, .12), (0, .065, .26), .055, 'white', n=6, steps=2); s.blob((0, .072, .255), .016, 'char', n=5, k=3); [s.spike((q * .07, .18, .04), (q * .11, .34, .02), .045, 'white', n=5, steps=2) for q in (-1, 1)]; eyes(.055, .13, .150, .020, 'glow'); [s.tube(bend([(q * .10, -.02, .03), (q * .17, -.03, .12), (q * .15, -.09, .16)], 4), [.03, .025, .02, .01, .01], 'white', n=5) for q in (-1, 1)]; ball(s, (0, -.02, .20), .05, 'glow', 7, 5)
    elif i == 5:
        s.blob((0, .06, 0), (.15, .19, .06), 'cream', n=9, k=5); eyes(.055, .09, .055, .030); s.tube(bend([(-.07, -.03, .055), (0, -.07, .06), (.07, -.03, .055)], 4), .012, 'red', n=4); [s.blob((q * .09, .02, .052), (.03, .02, .01), 'coral', n=5, k=3) for q in (-1, 1)]; [s.spike((x, .20, 0), (x * 1.5, .36 - abs(x), 0), .035, m, n=4, steps=1) for x, m in ((-.10, 'plum'), (0, 'gold'), (.10, 'teal'))]; [s.tube(bend([(q * .06, -.10, 0), (q * .12, -.20, .05), (q * .04, -.28, -.02), (q * .12, -.36, .04)], 7), .020, m, n=4, flat=(1, .35)) for q, m in ((-1, 'plum'), (1, 'teal'))]; [s.tube(bend([(q * .14, .02, 0), (q * .24, .08, .04), (q * .27, .20, .0)], 5), .016, m, n=4, flat=(1, .35)) for q, m in ((-1, 'teal'), (1, 'plum'))]
    else:
        s.tube([(0, 0, -.03), (0, 0, .03)], .15, 'gold', n=14); [s.spike((.14 * math.cos(a), .14 * math.sin(a), 0), (.23 * math.cos(a), .23 * math.sin(a), 0), .035, 'gold', n=4, steps=1) for a in np.linspace(0, TAU, 13)[:-1]]; s.blob((0, 0, .03), (.11, .11, .02), 'glow', n=10, k=3); eyes(.04, .02, .052, .016); s.slab(crescent(.11), .012, 'steel', c=(0, 0, -.036), rot=(0, 180, 0)); s.tube(bend([(-.04, -.035, .052), (0, -.055, .055), (.04, -.035, .052)], 4), .008, 'ink', n=3)


@prop(F, 64, n=3, ground=None)
def SkyFish(s, i):
    """A fish made of evening, 1.8 long, that swims in the air as if it were the canal: nose to +z, light along its side, fins like scarves. 0 gold, 1 blue, 2 rose. Slot Glow."""
    stuff(s); a, b = (('amber', 'coral'), ('sky', 'blue'), ('pink', 'plum'))[i]; s.rings([[(w * math.cos(t), h * math.sin(t) + y, z) for t in np.linspace(0, TAU, 9)[:-1]] for z, w, h, y in ((.82, .03, .03, 0), (.70, .13, .12, .01), (.42, .20, .22, .02), (.05, .19, .22, .02), (-.30, .11, .14, .02), (-.55, .04, .07, .02))], [b, a, a, a, b], crease=50)
    [s.blob((q * .135, .06, .58), (.02, .045, .045), 'glow', n=7, k=4) for q in (-1, 1)]; [s.blob((q * (.19 - .02 * k), .04 + .02 * (k % 2), .32 - .19 * k), (.015, .035, .05), 'glow', n=6, k=3) for q in (-1, 1) for k in range(4)]; [s.tube(bend([(q * .07, -.04, .76), (q * .17, -.10, .84), (q * .20, -.20, .80)], 5), .008, b, n=3) for q in (-1, 1)]
    for q in (-1, 1):
        two(s, [(q * .16, -.05, .36), (q * .50, -.22, .10), (q * .58, -.18, -.16), (q * .34, -.10, .02), (q * .16, -.06, .12)], b); two(s, [(q * .01, .03, -.48), (q * .12, .24, -.80), (q * .10, .30, -1.12), (q * .03, .10, -.88)], b); two(s, [(q * .01, .0, -.48), (q * .14, -.18, -.78), (q * .10, -.32, -1.06), (q * .03, -.06, -.88)], a)
    two(s, [(0, .22, .30), (0, .46, .04), (0, .42, -.22), (0, .22, -.16)], b); two(s, [(0, -.18, .05), (0, -.34, -.18), (0, -.12, -.24)], b)


@prop(F, 64, ground=None)
def Crane(s):
    """A folded paper bird with a letter in its beak, .8 across: how post goes round the castle. Slot Paint (its paper)."""
    stuff(s); two(s, [(0, -.05, .14), (.05, .02, 0), (0, .03, -.16)], 'paint'); two(s, [(0, -.05, .14), (-.05, .02, 0), (0, .03, -.16)], 'paint')
    for q in (-1, 1):
        two(s, [(q * .03, .02, .08), (q * .24, .15, .05), (q * .42, .10, -.06), (q * .20, .06, -.08), (q * .03, .02, -.08)], 'paint'); s.tube([(q * .03, .022, 0), (q * .40, .11, -.03)], .005, 'paint', n=3)
    s.tube([(0, -.01, .10), (0, .13, .24), (0, .14, .30), (0, .07, .40)], [.03, .022, .02, .003], 'paint', n=4, flat=(.5, 1.2)); s.tube([(0, .02, -.12), (0, .16, -.36)], [.035, .003], 'paint', n=4, flat=(.4, 1.2)); s.box((0, .02, .40), (.16, .11, .012), 'cream', rot=(10, 0, 6)); s.blob((0, .02, .408), (.02, .02, .008), 'red', n=6, k=3)


@prop(F, 64)
def BroomSweep(s):
    """A broom with nobody holding it, 1.7 high, leaning into the work, a little dust going before it."""
    stuff(s); s.tube([(0, .42, 0), (.05, 1.1, -.10), (.08, 1.72, -.20)], .022, 'woodt', n=6); s.tube([(-.05, .0, .16), (-.03, .22, .09), (0, .42, 0)], [(0, .20), (.5, .13), (1, .04)], 'amber', n=8, flat=(1.5, .7)); s.belt((-.01, .37, .02), .075, .055, .05, .02, 'red', n=8); s.belt((-.02, .28, .055), .12, .08, .03, .015, 'red', n=8); [s.blob((-.10 + .11 * k, .05 + .03 * (k % 2), .38 + .05 * (k % 3)), .05 - .008 * (k % 3), 'cream', n=5, k=3) for k in range(4)]; s.slab(star5(.05, 5, .45), .015, 'glow', c=(.16, .22, .36))


@prop(F, 64, ground=None)
def PourPot(s):
    """A teapot that pours by itself, .55 above the cup it's filling (the cup's foot at y 0). Slot Paint."""
    stuff(s)
    with s.at((-.20, .52, 0), (0, 0, -32)):
        s.lathe([(.08, -.09), (.13, -.03), (.13, .04), (.06, .10), (.05, .11)], 'pad', n=10); s.lathe([(.06, .11), (.03, .14), (.012, .15)], 'pad', n=8); ball(s, (0, .165, 0), .02, 'gold', 5, 3); s.tube(bend([(.12, -.02, 0), (.19, .02, 0), (.23, .10, 0)], 4), [(0, .032), (1, .014)], 'pad', n=6); s.ringtube((-.16, .01, 0), .06, .014, 'pad', n=9, k=4); s.slab(star5(.05, 5, .45), .02, 'gold', c=(0, 0, .125))
    s.tube(bend([(.045, .48, 0), (.06, .30, 0), (.04, .06, 0)], 5), [(0, .012), (.5, .015), (1, .012)], 'amber', n=5)
    s.lathe([(.05, 0), (.10, .012)], 'white', n=10, cap1='white'); mug(s, (.04, .012, 0), 'white', .05, .085, 'amber'); [ball(s, (.10 + .03 * k, .14 + .05 * k, .04 - .03 * k), .014, 'white', 4, 3) for k in range(3)]


@prop(F, 64, ground=None)
def WaterCan(s):
    """A watering can that knows when things are dry: tilted, a spray of drops 1.0 down to y 0. Slot Paint."""
    stuff(s)
    with s.at((-.22, 1.05, 0), (0, 0, -26)):
        s.lathe([(.15, -.15), (.155, .10), (.12, .15), (.10, .15)], 'paint', n=11, cap1='sky'); s.tube([(.13, -.08, 0), (.30, .06, 0), (.36, .16, 0)], [.035, .022, .022], 'paint', n=6); s.tube([(.35, .15, 0), (.40, .22, 0)], [.03, .075], 'brass', n=9); s.tube(bend([(-.14, -.08, 0), (-.30, .02, 0), (-.20, .22, 0), (.02, .26, 0), (.08, .15, 0)], 9), .016, 'brass', n=5); s.belt((0, -.02, 0), .155, .155, .03, .01, 'brass', n=11)
    [s.spike((.20 + .035 * (k % 5) + .16 * (1 - y), y + .05, (.04 * (k % 3 - 1)) * (2 - y)), (.215 + .035 * (k % 5) + .16 * (1 - y), y - .05, (.04 * (k % 3 - 1)) * (2 - y)), .016, 'sky', n=4, steps=1) for k in range(18) for y in [1.0 - .053 * k]]


@prop(F, 64, ground=None)
def QuillAir(s):
    """A quill writing on a long scroll, both in the air: .8 across, the scroll curling down."""
    stuff(s); f = lambda v: vec(0, .22 - .48 * v if v < .75 else -.14 - .10 * math.sin((v - .75) * 12), .02 + .10 * math.sin(v * 3.2) - (.10 * (1 - math.cos((v - .75) * 12)) if v > .75 else 0)); N = 10
    for k in range(N):
        a, b = f(k / N), f((k + 1) / N); [quadz(s, [a + vec(-.19, 0, 0), a + vec(.19, 0, 0), b + vec(.19, 0, 0), b + vec(-.19, 0, 0)], 'cream', vec(0, .2, e)) for e in (-1, 1)]
    s.tube([(-.23, .24, .02), (.23, .24, .02)], .030, 'tan', n=7); [ball(s, (q * .25, .24, .02), .035, 'gold', 6, 4) for q in (-1, 1)]; [s.box((-.02 - .02 * (k % 2), .15 - .055 * k, .055 + .012 * k), (.26 - .04 * (k % 3), .012, .006), 'char') for k in range(6)]; s.tube(bend([(.10, -.12, .14), (.17, .04, .20), (.30, .28, .20), (.36, .44, .16)], 7), [(0, .003), (.25, .012), (.55, .055), (1, .004)], 'pink', n=4, flat=(1.4, .22)); [s.slab(star5(.025, 5, .45), .008, 'glow', c=(x, y, .16)) for x, y in ((.02, -.10), (.16, -.20), (-.08, -.24))]


@prop(F, 64, ground=None)
def KnitAir(s):
    """Two needles knitting a scarf that has got rather long, their ball of wool rolling under them. Its foot at y 0. Slot Fabric."""
    stuff(s); [s.tube([(q * .26, 1.22, .05), (q * -.05, 1.02, 0)], .010, 'woodt', n=5) for q in (-1, 1)]; [ball(s, (q * .27, 1.23, .052), .022, 'red', 6, 4) for q in (-1, 1)]
    s.sheet(lambda u, v: vec((u - .5) * .24, 1.02 - 1.0 * v if v < .9 else .12, .02 + .05 * math.sin(v * 7) + (0 if v < .9 else (v - .9) * 3.2)), 3, 12, .022, 'cloth'); [s.box((0, 1.0 - .16 * k, .034 + .05 * math.sin((.02 + .16 * k) * 7)), (.245, .05, .030), 'white') for k in range(1, 6)]; ball(s, (.42, .10, .14), .10, 'cloth', 8, 6); s.tube(bend([(.10, 1.04, .02), (.28, .74, .06), (.30, .3, .12), (.40, .14, .14)], 8), .006, 'cloth', n=3)


@prop(F, 64, ground=None)
def BrushAir(s):
    """Three brushes and a palette at work on nothing in particular, trailing the colours of what they're thinking of, 1.4 across."""
    stuff(s); s.slab([(.26 * math.cos(a) * (1 if math.cos(a) < .3 else .86), .18 * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]], .025, 'wood', c=(-.42, -.12, .10), rot=(-30, 0, 14)); [ball(s, (-.42 + .17 * math.cos(a), -.12 + .11 * math.sin(a), .135), (.035, .03, .014), m, 6, 3) for a, m in zip((.3, 1.3, 2.3, 3.4, 4.6), ('coral', 'amber', 'lime', 'sky', 'plum'))]
    for k, (m, y) in enumerate((('coral', .20), ('amber', .10), ('sky', 0))):
        P = bend([(-.30, y - .05, 0), (-.05, y + .18, .05), (.25, y - .02, -.02), (.55, y + .16, .02)], 12); s.tube(P, [(0, .002), (.3, .04), (.8, .05), (1, .03)], m, n=4, flat=(1.0, .3)); e = P[-1]; s.tube([e, e + vec(.05, .035, .01), e + vec(.08, .05, .012)], [.004, .024, .016], m, n=6); s.tube([e + vec(.08, .05, .012), e + vec(.13, .08, .016), e + vec(.36, .22, .03)], [.018, .018, .008], ('steel' if k == 9 else 'dark'), n=5)


@prop(F, 128, ground=None)
def CarpetFly(s):
    """A flying carpet, 2.6 x 1.7, rippling, a tassel at each corner, cushions on it (sit at .14). Slot tile Cloth, slot Fabric."""
    stuff(s); f = lambda u, v, d=0.0: vec((u - .5) * 2.6, .07 * math.sin(u * 9 + v * 1.5) + .04 * math.sin(v * 5) + d, (v - .5) * 1.7); n, m = 12, 5
    for a in range(n):
        for b in range(m):
            for d, e in ((.02, 1), (-.02, -1)):
                rim = a in (0, n - 1) or b in (0, m - 1); quadz(s, [f(a / n, b / m, d), f((a + 1) / n, b / m, d), f((a + 1) / n, (b + 1) / m, d), f(a / n, (b + 1) / m, d)], 'wamber' if rim else 'tcloth' if False else ('cloth', 'wnavy')[(a + b) % 2] if e > 0 else 'wplum', (0, e, 0))
    [s.spike(f(u, v), f(u, v) + vec((u - .5) * .3, -.22, (v - .5) * .3), .045, 'gold', n=6, steps=2) for u in (0, 1) for v in (0, 1)]; [s.spike(f(u, k / 9), f(u, k / 9) + vec((u - .5) * .22, -.06, 0), .018, 'amber', n=4, steps=1) for u in (0, 1) for k in range(1, 9)]; s.slab(star5(.34, 8, .55), .012, 'wamber', c=tuple(f(.5, .5, .03)), rot=(90, 0, 0)); [cushion(s, f(u, .5, .10), .46, .15, .46, m_, (0, 20, 0)) for u, m_ in ((.26, 'wcoral'), (.74, 'wteal'))]


@prop(F, 64, n=3, ground=None)
def RuneRing(s, i):
    """A ring of light drawn on the air, lying flat, 2 across: 0 stars and spokes, 1 letters nobody reads any more, 2 a clock of moons. Slot Glow."""
    stuff(s); R = lambda r, w, n=28: [quadz(s, [(r * math.cos(a), 0, r * math.sin(a)), ((r + w) * math.cos(a), 0, (r + w) * math.sin(a)), ((r + w) * math.cos(b), 0, (r + w) * math.sin(b)), (r * math.cos(b), 0, r * math.sin(b))], 'glow', (0, e, 0)) for a, b in zip(np.linspace(0, TAU, n + 1), np.linspace(0, TAU, n + 1)[1:]) for e in (-1, 1)]
    R(.95, .035); R(.72, .020)
    if i == 0:
        [s.slab(star5(.09, 5, .45), .008, 'glow', c=(.845 * math.cos(a), 0, .845 * math.sin(a)), rot=(90, 0, 0)) for a in np.linspace(0, TAU, 9)[:-1]]; P = [vec(.72 * math.sin(k * 3 * TAU / 8), 0, .72 * math.cos(k * 3 * TAU / 8)) for k in range(9)]; [s.tube([a, b], .010, 'glow', n=3) for a, b in zip(P, P[1:])]
    elif i == 1:
        r = np.random.default_rng(6)
        for k in range(14):
            a = TAU * k / 14
            with s.at((.845 * math.cos(a), 0, .845 * math.sin(a)), (0, 90 - math.degrees(a), 0)):
                Q = r.integers(-1, 2, (4, 2)) * (.035, .07); [s.tube([(p[0], 0, p[1]), (q[0], 0, q[1])], .010, 'glow', n=3) for p, q in zip(Q, Q[1:]) if np.abs(p - q).sum() > 0]
        R(.42, .020, 16); [s.tube([(.42 * math.cos(a), 0, .42 * math.sin(a)), (.72 * math.cos(a + .5), 0, .72 * math.sin(a + .5))], .010, 'glow', n=3) for a in np.linspace(0, TAU, 7)[:-1]]
    else:
        for k in range(8):
            a = TAU * k / 8; q = k / 4 if k <= 4 else (8 - k) / 4; c = (.845 * math.cos(a), 0, .845 * math.sin(a)); s.slab([(.08 * math.cos(t), .08 * math.sin(t)) for t in np.linspace(0, TAU, 11)[:-1]] if q == 1 else crescent(.085, .15 + .3 * q), .008, 'glow', c=c, rot=(90, math.degrees(a), 0))
        s.slab([(.40 * (1 if k % 2 == 0 else .6) * math.sin(k * TAU / 24), .40 * (1 if k % 2 == 0 else .6) * math.cos(k * TAU / 24)) for k in range(24)], .008, 'glow', rot=(90, 0, 0))


@prop(F, 64, ground=None)
def StarSpiral(s):
    """A ribbon of light climbing round nothing, or round a trunk: 1.0 in radius, 3 high, one and a half turns, stars caught in it. Slot Glow."""
    stuff(s); N = 40; f = lambda u: vec((1 - .15 * u) * math.cos(u * TAU * 1.5), 3 * u, (1 - .15 * u) * math.sin(u * TAU * 1.5)); w = lambda u: .16 * math.sin(math.pi * u) ** .5
    [quadz(s, [f(a) - vec(0, w(a), 0), f(b) - vec(0, w(b), 0), f(b) + vec(0, w(b), 0), f(a) + vec(0, w(a), 0)], 'glow', d * (f((a + b) / 2) * vec(1, 0, 1))) for a, b in zip(np.linspace(0, 1, N + 1), np.linspace(0, 1, N + 1)[1:]) for d in (-1, 1)]; [s.slab(star5(.10 + .05 * (k % 3), 5, .45), .03, 'glow', c=tuple(f((k + .5) / 13) * vec(1.12, 1, 1.12) + vec(0, .22 * (-1) ** k, 0)), rot=(0, k * 70, 0)) for k in range(13)]


CONSTEL = {0: ([(-1.6, .2), (-1.0, .9), (-.7, .3), (-.2, .4), (.5, .2), (1.1, .5), (1.8, .1), (.6, -.5), (-.1, -.6), (.8, -1.0), (-.3, -1.1)], [(0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (4, 5), (5, 6), (4, 7), (3, 8), (7, 9), (8, 10)]),
           1: ([(-1.5, -.3), (-1.1, -.9), (1.0, -.9), (1.6, -.2), (0, -.3), (0, 1.3), (.9, 0), (-.7, .1)], [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 4), (5, 7), (7, 4)]),
           2: ([(-1.4, -.6), (-1.6, .7), (-.7, 0), (0, 1.0), (.7, 0), (1.6, .7), (1.4, -.6)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0)]),
           3: ([(-2.2, .5), (-1.7, 0), (-2.2, -.4), (-.9, .3), (.3, .8), (1.4, .5), (1.9, 0), (1.2, -.5), (.1, -.5), (-.9, -.2), (.4, 1.4), (.1, 1.7)], [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 1), (4, 10), (10, 11)]),
           4: ([(-1.6, 0), (-1.1, .6), (-.5, 0), (-1.1, -.6), (.4, 0), (1.5, 0), (1.5, -.6), (1.0, 0), (1.0, -.5)], [(0, 1), (1, 2), (2, 3), (3, 0), (2, 4), (4, 7), (7, 5), (5, 6), (7, 8)])}


@prop(F, 64, n=5, ground=None)
def Constel(s, i):
    """A constellation come indoors, about 3.4 across, facing +-z: 0 a fox, 1 a ship, 2 a crown, 3 a whale, 4 a key. Slot Glow."""
    stuff(s); P, E = CONSTEL[i]; z = lambda k: .22 * math.sin(k * 2.3); [s.tube([(*P[a], z(a)), (*P[b], z(b))], .012, 'sky', n=3) for a, b in E]; [s.slab(star5(.11 + .05 * (k % 3), 5, .45), .05, 'glow', c=(x, y, z(k)), rot=(0, 0, k * 25), bulge=.02) for k, (x, y) in enumerate(P)]; [s.gem((x * .7 + .3 * math.sin(k * 5), y * .8 + .35 * math.cos(k * 4), z(k) + .2), .025, .09, 'glow', n=4) for k, (x, y) in enumerate(P)]


@prop(F, 64, n=3, ground=None)
def Islet2(s, i):
    """A small piece of somewhere else, floating indoors, 1.4 across: 0 a cottage with its lamp lit, 1 a tree and a swing, 2 a pond that never stops spilling. Slots Leaf, Glow, Petal."""
    stuff(s); s.rings([s.ring((.05 * k, y, 0), r, r * .85, 9, phase=.3 * k) for k, (y, r) in enumerate(((-.75, .03), (-.45, .24), (-.18, .50), (0, .68)))], ['rock', 'rock', 'dark'], crease=30, cap1='moss'); s.lathe([(.69, -.03), (.66, .05), (.40, .10)], 'moss', n=9, sz=.85, cap1='moss'); [s.tube(bend([(.45 * math.cos(a), -.1, .36 * math.sin(a)), (.52 * math.cos(a), -.35, .42 * math.sin(a)), (.42 * math.cos(a), -.55, .34 * math.sin(a))], 4), [(0, .03), (1, .003)], 'leaf', n=4) for a in (.3, 1.8, 3.0, 4.6)]
    if i == 0:
        s.box((0, .28, 0), (.40, .36, .34), 'cream', bevel=.01); s.rings([[(x, y, z) for x, y in ((-.29, .42), (0, .78), (.29, .42), (.24, .40), (0, .70), (-.24, .40))] for z in (-.24, .24)], 'coral', crease=20); s.box((.0, .22, .175), (.10, .22, .02), 'dark'); [s.box((q * .13, .32, .175), (.08, .09, .02), 'glow') for q in (-1, 1)]; s.box((.13, .72, -.06), (.08, .24, .08), 'stone'); [s.blob((.13 + .03 * k, .90 + .09 * k, -.06), .05 + .012 * k, 'white', n=6, k=4) for k in range(3)]; [flower(s, (x, .08, z), .14, .05, k % 3) for k, (x, z) in enumerate(((-.36, .22), (.34, .24), (.44, -.05), (-.42, -.1)))]
    elif i == 1:
        s.tube(bend([(-.1, .05, 0), (-.16, .4, .02), (-.06, .72, 0)], 5), [(0, .10), (1, .05)], 'bark', n=7); s.tube([(-.10, .62, 0), (.36, .74, 0)], [.05, .03], 'bark', n=5); [clump(s, p, r, 'petal', n=8, b=5) for p, r in (((-.10, 1.0, 0), .36), ((.24, .92, .05), .24), ((-.38, .84, -.02), .22))]; [s.tube([(x, .72, 0), (x, .26, 0)], .006, 'rope', n=3) for x in (.20, .34)]; s.box((.27, .25, 0), (.18, .02, .09), 'wood')
    else:
        s.lathe([(.40, .10), (.42, .12), (.36, .13)], 'stone', n=10, sz=.85, cap1='sky'); s.tube(bend([(.38, .12, .05), (.62, .08, .06), (.70, -.15, .06), (.68, -.7, .06)], 7), [(0, .07), (.4, .09), (1, .03)], 'sky', n=5, flat=(1, .5)); [card(s, [(-.07, 0), (0, .08), (.07, 0), (0, -.08)], 'leaf', at=(x, .145, z), rot=(90, 0, 0)) for x, z in ((-.12, .08), (.10, -.12))]; [s.tube([(x, .10, z), (x + .02, .46 + .06 * k, z)], .010, 'leaf', n=3) for k, (x, z) in enumerate(((-.40, -.12), (-.36, -.20), (-.44, -.04)))]; [s.blob((x + .02, .48 + .06 * k, z), (.022, .06, .022), 'dark', n=5, k=3) for k, (x, z) in enumerate(((-.40, -.12), (-.36, -.20), (-.44, -.04)))]; s.blob((.02, .17, .02), (.05, .03, .06), 'amber', n=6, k=4)


@prop(F, 64, n=3, ground=None)
def BubbleW(s, i):
    """A bubble with something in it, .6 across, drawn by its shine alone: 0 a goldfish, 1 a rose, 2 a small moon. Slot Glow."""
    stuff(s); s.ringtube((0, 0, 0), .29, .008, 'sky', n=18, k=3); s.ringtube((0, 0, 0), .29, .006, 'pink', n=18, k=3, rot=(0, 90, 0)); s.tube([(.24 * math.cos(a), .24 * math.sin(a), .12) for a in np.linspace(1.9, 2.9, 6)], [(0, .003), (.5, .022), (1, .003)], 'white', n=4); s.blob((.12, -.16, .19), (.022, .016, .01), 'white', n=5, k=3)
    if i == 0:
        s.blob((0, 0, 0), (.12, .08, .05), 'amber', n=8, k=5); [two(s, [(-.10, 0, 0), (-.21, .08, .02), (-.18, 0, 0), (-.21, -.08, -.02)], 'coral')]; [s.blob((.07, .015, q * .04), .014, 'ink', n=5, k=3) for q in (-1, 1)]; two(s, [(-.04, .07, 0), (.03, .075, 0), (-.05, .13, 0)], 'coral')
    elif i == 1:
        s.tube([(0, -.18, 0), (.01, .02, 0)], .010, 'green', n=4); [s.blob((.05 * math.cos(a), .06 + .012 * k, .05 * math.sin(a)), (.05, .045, .03), 'pink', n=6, k=4, rot=(0, -math.degrees(a) + 90, 0)) for k, a in enumerate(np.linspace(0, TAU, 6)[:-1])]; ball(s, (0, .09, 0), .035, 'coral', 6, 4); [two(s, [(0, -.08, 0), (q * .08, -.03, .02), (q * .05, -.09, 0)], 'green') for q in (-1, 1)]
    else:
        s.slab(crescent(.14, .48), .05, 'glow', c=(-.03, 0, 0)); [s.slab(star5(.03, 5, .45), .01, 'glow', c=(x, y, 0)) for x, y in ((.12, .10), (.15, -.06), (-.02, .19))]


@prop(F, 64, ground=None)
def BookFlock(s):
    """Seven books flying south, in a V, 3.4 across, nose to +z. Slot none: every one its own colour."""
    stuff(s)
    for k, (x, z) in enumerate(((0, .9), (-.55, .4), (.6, .45), (-1.05, -.1), (1.1, -.05), (-1.6, -.65), (1.65, -.55))):
        up = (.16, -.06, .20, .05, -.08, .14, 0)[k]; f = (.10, .22, .04, .16, .24, .08, .18)[k]
        with s.at((x, up, z), (0, 0, 0)):
            for q in (-1, 1):
                quadz(s, [(0, -.012, -.17), (q * .24, f - .012, -.17), (q * .24, f - .012, .17), (0, -.012, .17)], 'b%d' % (k % 7), (0, -1, 0)); quadz(s, [(0, .012, -.155), (q * .225, f + .012, -.155), (q * .225, f + .012, .155), (0, .012, .155)], 'page', (0, 1, 0)); quadz(s, [(0, .03, -.15), (q * .10, .06 + f * .5, -.15), (q * .20, f + .02, -.15), (q * .20, f + .02, .15), (q * .10, .06 + f * .5, .15), (0, .03, .15)], 'cream', (0, 1, 0))
            s.tube(bend([(0, -.01, -.16), (.02, -.06, -.30), (-.02, -.03, -.42)], 4), .008, 'red', n=3)


@prop(F, 64)
def Cauldron(s):
    """A cauldron at a rolling boil, 1.1 across, stars for bubbles, its ladle going round by itself. Slot Glow (the brew)."""
    stuff(s); s.lathe([(.18, .22), (.42, .30), (.54, .56), (.50, .84), (.44, .92), (.52, .98), (.55, 1.02), (.48, 1.02), (.44, .92)], 'iron', n=14, cap1='glow'); [leg(s, (.28 * math.cos(a), .34, .28 * math.sin(a)), (.46 * math.cos(a), 0, .46 * math.sin(a)), .06, 'iron', 'iron') for a in (.5, 2.6, 4.7)]; [s.ringtube((q * .56, .78, 0), .09, .022, 'iron', n=9, k=4, rot=(0, 90, 0)) for q in (-1, 1)]; [ball(s, (.26 * math.cos(k * 2.4), .95 + .02 * (k % 2), .26 * math.sin(k * 2.4)), .05 + .02 * (k % 3), 'glow', 7, 4) for k in range(7)]; [s.slab(star5(.045 + .015 * (k % 2), 5, .45), .02, 'glow', c=(.22 * math.cos(k * 1.9), 1.15 + .13 * k, .20 * math.sin(k * 1.9)), rot=(20, k * 50, 0)) for k in range(6)]; s.tube([(.14, .90, .10), (.34, 1.42, .22)], .022, 'woodt', n=5); [s.tube([(x, .05, z), (x * -.3, .10, z * -.3)], .05, 'bark', n=6) for x, z in ((.34, .1), (-.30, .16), (.05, -.34))]; [s.tube([(x, .06, z), (x * 1.1, .30, z)], [(0, .06), (.4, .05), (1, .001)], 'flame', n=5) for x, z in ((.1, .05), (-.12, .08), (.02, -.12))]


@prop(F, 64, ground=None)
def NoteRibbon(s):
    """A tune, seen: five lines of light waving through the air, 4 long, notes hopping along it. Slot Glow."""
    stuff(s); f = lambda u, j: vec((u - .5) * 4, .22 * math.sin(u * 7) + .09 * (j - 2) * (1 + .4 * math.sin(u * 5)), .25 * math.cos(u * 6)); [s.tube([f(u, j) for u in np.linspace(0, 1, 17)], .006, 'glow', n=3) for j in range(5)]
    for k in range(9):
        u = .06 + .11 * k; p = f(u, (k * 3) % 5); m = ('coral', 'amber', 'lime', 'sky', 'plum')[k % 5]; s.blob(p, (.075, .055, .04), m, n=7, k=4, rot=(0, 0, 24)); s.tube([p + vec(.065, .02, 0), p + vec(.065, .32, 0)], .010, m, n=4); k % 2 and s.slab([(0, 0), (.12, -.08), (.13, -.18), (.08, -.10), (0, -.08)], .014, m, c=p + vec(.065, .32, 0)); k % 4 == 2 and s.tube([p + vec(.065, .31, 0), f(u + .11, (k * 3 + 3) % 5) + vec(.065, .31, 0)], .018, m, n=4)


@prop(F, 128, ground=None)
def MiniCastle(s):
    """The whole place in miniature, 2.2 across, turning on a disc of cloud: the ring of halls, their roofs, the great tree in the middle with its crystal lit. Slots Petal, Glow."""
    stuff(s); s.lathe([(.5, -.30), (.95, -.10), (1.08, .02), (1.0, .06)], 'rock', n=20, cap1='moss'); [s.blob((1.12 * math.cos(a), -.10 + .05 * math.sin(a * 3), 1.12 * math.sin(a)), (.26, .12, .26), 'white', n=8, k=4) for a in np.linspace(0, TAU, 12)[:-1]]
    for k in range(24):
        a = 360 * k / 24; h = .12 + .045 * (5 if k in (23, 0, 1) else 4 if k in (21, 22, 2, 3) else 3 if k in (4, 5, 19, 20) else 1)
        with s.at((0, .06, 0), (0, a, 0)):
            s.box((0, h / 2, .86), (.235, h, .20), 'cream'); s.rings([[(-.12, h, z), (.12, h, z), (.12, h + (.12 if z == .86 else .0), z), (-.12, h + (.12 if z == .86 else .0), z)] for z in (.745, .86, .975)], ('plum', 'coral', 'teal')[k // 8], crease=20); s.box((0, .06, .757), (.05, .07, .01), 'glow')
            k % 4 == 0 and (s.lathe([(0, 0)], 'cream') if False else s.tube([(.12, 0, .76), (.12, h + .10, .76)], .035, 'cream', n=7), s.spike((.12, h + .09, .76), (.12, h + .30, .76), .05, 'plum', n=7, steps=1))
    with s.at((0, .06, .93)):
        s.lathe([(.10, .2), (.085, .5), (.10, .70), (.11, .74)], 'cream', n=9); s.spike((0, .73, 0), (.02, 1.10, 0), .125, 'plum', n=9, steps=2); s.blob((0, .62, -.092), (.045, .045, .01), 'glow', n=8, k=3)
    s.ringtube((0, .07, 0), .34, .03, 'sky', n=20, k=3, rot=(90, 0, 0)); s.tube(bend([(0, .05, 0), (.02, .22, .01), (0, .40, 0)], 5), [(0, .12), (.4, .07), (1, .06)], 'bark', n=8); [clump(s, p, r, 'petal', n=9, b=5) for p, r in (((0, .60, 0), .26), ((.24, .50, .06), .18), ((-.22, .52, -.08), .19), ((.04, .50, .25), .17), ((-.05, .50, -.25), .17))]; s.gem((0, .24, .10), .05, .20, 'glow', n=6)


@prop(F, 64, ground=None)
def Shards(s):
    """Pieces of a mirror that never got over it, turning about one another in a rising spiral, 2.4 high, 1.2 across. Slot Crystal."""
    stuff(s); r = np.random.default_rng(9)
    for k in range(16):
        u = k / 15; a = u * TAU * 1.4; q = .60 - .25 * u; w = r.uniform(.10, .20); s.slab([(-w, -w * .6), (w * .2, -w * 1.2), (w, .1 * w), (w * .3, w * 1.3), (-w * .7, w * .6)], .014, 'crystal' if k % 3 else 'steel', c=(q * math.cos(a), -1.2 + 2.4 * u, q * math.sin(a)), rot=(r.uniform(-40, 40), r.uniform(0, 360), r.uniform(0, 90)), edge='gold')


@prop(F, 64)
def StarDoor(s):
    """A door standing by itself, half open on somewhere full of stars, 2.8 high. Slots Paint, Glow."""
    stuff(s); P = arch_pts(0, 1.3, 0, 2.3, 'round', 9); s.tube([(x, y, 0) for x, y in P], .11, 'gold', n=6); quadz(s, [(x, y, -.03) for x, y in P], 'night', (0, 0, 1)); quadz(s, [(x, y, -.05) for x, y in P], 'plum', (0, 0, -1)); r = np.random.default_rng(4); [s.slab(star5(.03 + .035 * r.random(), 5, .45), .012, 'glow', c=(r.uniform(-.5, .5), r.uniform(.3, 2.2), -.005)) for _ in range(14)]; s.slab(crescent(.20), .02, 'glow', c=(.16, 1.78, 0))
    with s.at((-.62, 0, .04), (0, -62, 0)):
        Q = [(x + .62, y) for x, y in arch_pts(0, 1.2, .04, 2.2, 'round', 9)]; s.slab(Q, .08, 'paint'); [s.box((.62, y, .05), (1.04, .10, .03), 'iron') for y in (.5, 1.6)]; ball(s, (1.10, 1.1, .08), .05, 'gold', 7, 5); s.slab(star5(.16, 5, .45), .03, 'gold', c=(.62, 1.15, .05))
    s.box((0, .04, .25), (1.7, .08, .9), 'stone', bevel=.02); [s.slab(star5(.05, 5, .45), .015, 'glow', c=(.3 * math.sin(k * 2), .4 + .35 * k, .35 + .12 * (k % 3)), rot=(0, k * 40, 0)) for k in range(5)]


@prop(F, 64, ground=None)
def CandleRing(s):
    """A dozen candles in the air, at different heights, 2.4 across. Slot Glow (their flames)."""
    stuff(s)
    for k in range(12):
        a = k * 2.4; q = 1.15 * math.sqrt((k + .5) / 12); h = .22 + .08 * (k % 3); y = .26 * math.sin(k * 1.7); p = vec(q * math.cos(a), y, q * math.sin(a)); s.tube([p, p + vec(0, h, 0)], [.040, .034], 'wax', n=6); s.tube([p + vec(.034, h, 0), p + vec(.040, h * .4, 0)], [.010, .016], 'wax', n=4); s.tube([p + vec(0, h, 0), p + vec(0, h + .05, 0), p + vec(.01, h + .15, 0)], [(0, .012), (.4, .030), (1, .001)], 'glow', n=5)


# ------------------------------------------------------------------ the schools' own things
@prop(F, 64)
def Bellows(s):
    """The fire school's great bellows on a frame, its handle a horned lizard's neck, 2.2 long, its nozzle to +z. (It breathes by itself.)"""
    stuff(s); [s.box((q * .5, .45, z), (.12, .9, .12), 'darky', bevel=.02) for q in (-1, 1) for z in (-.6, .4)]; s.box((0, .82, -.1), (1.14, .10, 1.2), 'dark', bevel=.02)
    for y, r in ((.92, 0), (1.48, 9)):
        s.slab([(-.42, -.75), (.42, -.75), (.46, -.1), (.12, .72), (-.12, .72), (-.46, -.1)], .07, 'wood', c=(0, y, 0), rot=(90 - r, 0, 0)); s.slab(star5(.20, 5, .45), .03, 'gold', c=(0, y + .06, -.22), rot=(90 - r, 0, 0))
    s.rings([[(x * w, y, z * w) for x, z in ((-.40, -.70), (.40, -.70), (.44, -.1), (.11, .66), (-.11, .66), (-.44, -.1))] for y, w in ((.94, 1), (1.06, .84), (1.18, 1.02), (1.30, .84), (1.44, .98))], 'leather', crease=25); s.tube([(0, .98, .66), (0, .96, 1.15)], [.11, .05], 'iron', n=8); s.tube(bend([(0, 1.52, -.7), (0, 1.70, -1.0), (0, 1.95, -1.05)], 5), [(0, .07), (1, .09)], 'wood', n=7); s.blob((0, 2.0, -1.12), (.10, .09, .16), 'wood', n=7, k=4); [s.spike((q * .05, 2.06, -1.04), (q * .12, 2.22, -.96), .03, 'gold', n=4, steps=1) for q in (-1, 1)]


@prop(F, 64)
def Kiln(s):
    """A clay kiln shaped like a sitting toad, its mouth full of fire, 1.9 high, facing +z. Slots Paint (its glaze), Flame."""
    stuff(s); s.blob((0, .72, 0), (.72, .78, .66), 'cap' if False else 'stone', n=12, k=6); s.lathe([(.82, 0), (.80, .14), (.66, .20)], 'stone', n=12); s.lathe([(.20, 1.40), (.17, 1.65), (.23, 1.85), (.19, 1.86)], 'stone', n=9, cap1='char'); P = arch_pts(0, .72, .22, .62, 'round', 8); s.tube([(x, y, .60) for x, y in P], .07, 'paint', n=6); quadz(s, [(x, y, .635) for x, y in P], 'ember', (0, 0, 1)); [s.tube([(x, .28, .66), (x * 1.1, .56 + .1 * (k % 2), .67)], [(0, .08), (.4, .07), (1, .001)], 'flame', n=5) for k, x in enumerate((-.18, 0, .18))]
    for q in (-1, 1):
        s.blob((q * .38, 1.30, .34), (.17, .17, .17), 'paint', n=9, k=5); s.blob((q * .40, 1.32, .47), (.08, .09, .05), 'glow', n=7, k=4); s.tube(bend([(q * .62, .5, .2), (q * .86, .30, .40), (q * .74, .08, .58)], 5), [(0, .16), (.5, .13), (1, .09)], 'stone', n=7); paw(s, (q * .74, 0, .64), .14, 'paint')


@prop(F, 64)
def Grate(s):
    """A plank bridge of iron grating, 2.6 long (along x), 1.4 wide, with a rail each side."""
    stuff(s); [s.box((0, -.03, z), (2.6, .08, .07), 'iron') for z in np.linspace(-.66, .66, 6)]; [s.box((x, -.01, 0), (.07, .07, 1.4), 'iron') for x in np.linspace(-1.26, 1.26, 9)]
    for q in (-1, 1):
        [s.tube([(x, 0, q * .66), (x, .92, q * .68)], .03, 'iron', n=5) for x in (-1.2, 0, 1.2)]; s.tube([(-1.25, .92, q * .68), (1.25, .92, q * .68)], .04, 'brass', n=6); s.tube([(-1.25, .48, q * .67), (1.25, .48, q * .67)], .022, 'iron', n=4); [ball(s, (x, .98, q * .68), .06, 'brass', 6, 4) for x in (-1.2, 1.2)]


@prop(F, 64)
def IceSlide(s):
    """A slide of blue ice, from 4.0 up (at z 0) down to the floor at z 6.6, curling a little, 1.3 wide inside, snow along its lips. Slot Crystal."""
    stuff(s); N = 16; f = lambda u: vec(1.6 * math.sin(u * math.pi) * (1 - u * .3), 4.0 * (1 - u) ** 1.35 + .06, 6.6 * u); w = [(-.78, .55), (-.62, .12), (0, 0), (.62, .12), (.78, .55)]
    for a, b in zip(np.linspace(0, 1, N + 1), np.linspace(0, 1, N + 1)[1:]):
        for (x0, y0), (x1, y1) in zip(w, w[1:]):
            P = [f(a) + vec(x0, y0, 0), f(a) + vec(x1, y1, 0), f(b) + vec(x1, y1, 0), f(b) + vec(x0, y0, 0)]; m = (x0 + x1) / 2; quadz(s, P, 'crystal', vec(-m, 1, .3)); quadz(s, [p - vec(0, .10, 0) for p in P], 'sky', vec(m, -1, -.3))
    for q in (-1, 1):
        s.tube([f(u) + vec(q * .80, .57, 0) for u in np.linspace(0, 1, 12)], [(0, .10), (.5, .13), (1, .09)], 'white', n=6)
    for u in (.12, .32, .52):
        p = f(u); [s.spike((p[0] + q * .5, 0, p[2]), (p[0] + q * .45, p[1] + .05, p[2]), .20, 'crystal', n=6, steps=2) for q in (-1, 1)]


@prop(F, 64)
def Igloo(s):
    """A snow house to sit in, 3.2 across, 2.3 high, its door to +z, a lamp and a rug inside. Slots Glow, Fabric."""
    stuff(s); N, K = 14, 6; R = 1.6
    for j in range(K):
        a0, a1 = math.pi / 2 * j / K, math.pi / 2 * (j + 1) / K
        for k in range(N):
            b0, b1 = TAU * k / N + (.22 if j % 2 else 0), TAU * (k + 1) / N + (.22 if j % 2 else 0); mid = (b0 + b1) / 2
            if j < 3 and abs((mid - math.pi / 2 + math.pi) % TAU - math.pi) < .52:
                continue
            f = lambda a, b, r=R: vec(r * math.cos(a) * math.cos(b), r * math.sin(a) * 1.35, r * math.cos(a) * math.sin(b)); d = f((a0 + a1) / 2, mid); P = [f(a0 + .02, b0 + .02), f(a0 + .02, b1 - .02), f(a1 - .02, b1 - .02), f(a1 - .02, b0 + .02)]; quadz(s, P, ('white', 'sky')[(j + k) % 5 == 0], d); quadz(s, [p * vec(.93, .95, .93) for p in P], 'white', -d)
    s.rings([[(x * q, y * q + .0, z) for x, y in arch_pts(0, 1.7, 0, 1.45, 'round', 8)] for z, q in ((1.0, 1), (2.0, 1), (2.0, .80), (1.0, .80))], 'white', crease=25, cap0=False, cap1=False, closed=False); s.lathe([(1.35, .012), (1.35, .03)], 'cloth', n=14, cap1='cloth'); cushion(s, (-.6, .14, -.4), .6, .22, .6, 'wcoral'); cushion(s, (.55, .14, -.5), .6, .22, .6, 'wsky'); s.gem((0, 1.55, 0), .12, .36, 'glow', n=7)


@prop(F, 64, n=2)
def SnowFolk(s, i):
    """Snow people with ideas: 0 a bear in a top hat with a cane, 1.5 high, 1 a hare in a scarf, skating. Facing +z."""
    stuff(s); s.blob((0, .38, 0), (.42, .42, .40), 'white', n=10, k=6); s.blob((0, .92, .02), (.31, .30, .30), 'white', n=10, k=6); [s.blob((q * .10, 1.24 if i == 0 else 1.24, .24), (.028, .034, .02), 'coal', n=5, k=3) for q in (-1, 1)]
    s.blob((0, 1.20, .04), (.23, .21, .22), 'white', n=9, k=5); s.blob((0, 1.15, .24), (.10, .075, .08), 'white', n=8, k=4); s.blob((0, 1.18, .315), (.035, .025, .02), 'coal', n=6, k=3); [s.blob((0, y, z), .03, 'coal', n=5, k=3) for y, z in ((.98, .315), (.84, .32), (.52, .395))]
    if i == 0:
        [s.blob((q * .17, 1.37, 0), (.075, .075, .04), 'white', n=7, k=4) for q in (-1, 1)]; s.lathe([(.26, 1.38), (.26, 1.40), (.16, 1.41), (.18, 1.70)], 'char', n=11, cap1='char'); s.belt((0, 1.45, 0), .165, .165, .06, .012, 'red', n=11); [s.tube(bend([(q * .28, .98, .05), (q * .48, .86, .16), (q * .50, .70, .30)], 4), .06, 'white', n=6) for q in (-1, 1)]; s.tube([(.52, .02, .34), (.50, .95, .32)], .022, 'woodt', n=5); ball(s, (.50, .98, .32), .05, 'gold', 6, 4)
    else:
        [s.tube(bend([(q * .08, 1.36, 0), (q * .15, 1.62, -.05), (q * (.20 if q > 0 else .34), 1.84 if q > 0 else 1.66, -.04)], 5), [(0, .055), (.5, .07), (1, .015)], 'white', n=6) for q in (-1, 1)]; s.belt((0, 1.06, .02), .24, .23, .09, .035, 'wcoral', n=10); s.tube(bend([(.16, 1.04, .20), (.30, .96, .10), (.55, 1.0, -.10), (.72, .92, -.20)], 6), .05, 'wcoral', n=5, flat=(1.2, .4)); [s.tube(bend([(q * .28, .98, .02), (q * .56, 1.06, .06), (q * .72, 1.16, .10)], 4), [(0, .06), (1, .045)], 'white', n=6) for q in (-1, 1)]; [s.box((q * .18, .02, .05), (.03, .05, .50), 'steel') for q in (-1, 1)]


@prop(F, 64, ground=None)
def SkatesAir(s):
    """A pair of skates out on the ice by themselves, one foot after the other, .8 across, a scarf where the skater's neck would be. Foot at y 0."""
    stuff(s)
    for x, y, z, a in ((-.10, .02, .14, 0), (.12, .16, -.24, 30)):
        with s.at((x, y, z), (a, 0, 0)):
            s.box((0, .02, 0), (.022, .05, .40), 'steel'); s.box((0, .055, 0), (.08, .02, .30), 'dark'); s.blob((0, .11, .07), (.055, .055, .12), 'cream', n=7, k=4); s.tube([(0, .09, -.05), (0, .32, -.06)], [(0, .06), (1, .072)], 'cream', n=7, cap1='dark'); s.belt((0, .31, -.06), .075, .075, .05, .015, 'white', n=7)
    s.tube(bend([(-.14, 1.28, .06), (0, 1.22, .16), (.14, 1.28, .06), (0, 1.33, -.06), (-.14, 1.28, .06)], 9), .045, 'wcoral', n=5); s.tube(bend([(.05, 1.28, -.06), (.02, 1.30, -.34), (.12, 1.20, -.58), (.02, 1.24, -.80)], 7), .055, 'wcoral', n=5, flat=(1.2, .35))


@prop(F, 64, ground=None)
def BoltArc(s):
    """Lightning that has found somewhere to be: an arc 3.0 long along x, from y 0 to y 0, jumping .9. Slot Glow."""
    stuff(s); r = np.random.default_rng(2); P = [vec(-1.5 + 3 * u, .9 * math.sin(u * math.pi) + r.uniform(-.13, .13) * (0 < u < 1), r.uniform(-.16, .16) * (0 < u < 1)) for u in np.linspace(0, 1, 12)]; s.tube(P, [(0, .02), (.5, .045), (1, .02)], 'glow', n=4); [s.tube([P[k], P[k] + vec(.15, .22 * q, .10 * q), P[k] + vec(.24, .42 * q, .04)], [(0, .025), (1, .001)], 'glow', n=3) for k, q in ((3, 1), (5, -1), (7, 1), (9, -1))]


@prop(F, 64, n=3, ground=None)
def Kite(s, i):
    """A kite with nobody on the end of it, 1.3 wide, its tail a string of bows: 0 a ray, 1 a star, 2 a dragon's head. Facing +z."""
    stuff(s); m, t = (('teal', 'lime'), ('amber', 'coral'), ('coral', 'amber'))[i]; O = ([(0, .55), (.30, .28), (.72, .05), (.25, -.18), (0, -.62), (-.25, -.18), (-.72, .05), (-.30, .28)], star5(.66, 5, .50), [(0, .45), (.22, .62), (.30, .30), (.62, .34), (.42, 0), (.30, -.35), (0, -.60), (-.30, -.35), (-.42, 0), (-.62, .34), (-.30, .30), (-.22, .62)])[i]
    s.slab(O, .02, m, bulge=.05); s.tube([(0, O[0][1], -.02), (0, -.55, -.02)], .012, 'woodt', n=4); s.tube([(-.5, .08, -.02), (.5, .08, -.02)], .012, 'woodt', n=4); [s.blob((q * .16, .08, .04), (.07, .09, .02), 'white', n=7, k=4) for q in (-1, 1)]; [s.blob((q * .16, .07, .06), (.03, .04, .01), 'ink', n=5, k=3) for q in (-1, 1)]; s.tube(bend([(-.12, -.18, .04), (0, -.24, .05), (.12, -.18, .04)], 4), .012, 'red', n=4)
    P = bend([(0, -.55, 0), (.14, -.95, .10), (-.12, -1.35, 0), (.10, -1.8, .08)], 12); s.tube(P, .006, 'rope', n=3); [[s.slab([(0, 0), (q * .10, .06), (q * .10, -.06)], .010, (t, m)[k % 2], c=tuple(P[2 + 2 * k])) for q in (-1, 1)] for k in range(5)]


@prop(F, 64, n=2)
def VegBed(s, i):
    """A raised bed 2.4 x 1.0 of things that answer back: 0 cabbages with faces and carrots, 1 singing pumpkins and beans on a frame. Slot Leaf."""
    stuff(s); [s.box((0, y, q * .48), (2.4, .17, .06), 'plank', bevel=.01) for y in (.10, .28) for q in (-1, 1)]; [s.box((q * 1.17, y, 0), (.06, .17, .94), 'plank', bevel=.01) for y in (.10, .28) for q in (-1, 1)]; [s.box((q * 1.15, .22, e * .46), (.10, .46, .10), 'darky') for q in (-1, 1) for e in (-1, 1)]; quadz(s, [(-1.15, .32, -.46), (1.15, .32, -.46), (1.15, .32, .46), (-1.15, .32, .46)], 'dark', (0, 1, 0))
    face = lambda x, y, z, r: ([s.blob((x + q * r * .35, y, z), (r * .13, r * .18, .02), 'ink', n=5, k=3) for q in (-1, 1)], s.blob((x, y - r * .35, z), (r * .16, r * .12, .02), 'red', n=6, k=3))
    if i == 0:
        for k, x in enumerate((-.85, -.30, .25)):
            r = .19 + .02 * (k % 2); s.blob((x, .47, .14), (r, r * .9, r), 'lime', n=9, k=5); [card(s, [(-.10, 0), (-.12, .14), (0, .24), (.12, .14), (.10, 0)], 'leaf', at=(x + r * .75 * math.cos(a), .36, .14 + r * .75 * math.sin(a)), rot=(28, 90 - math.degrees(a), 0), dome=-.03) for a in np.linspace(0, TAU, 7)[:-1]]; face(x, .49, .14 + r - .005, r)
        [([s.tube([(x, .36, z), (x + .07 * math.cos(a), .60, z + .07 * math.sin(a))], [(0, .008), (.7, .022), (1, .002)], 'leaf', n=3) for a in (0, 1.6, 3.2, 4.8)], s.lathe([(0, 0)], 'amber') if False else ball(s, (x, .345, z), .045, 'coral', 6, 4)) for x in (.62, .82, 1.02) for z in (-.22, .08, .32)]; [flower(s, (x, .32, -.30), .24, .06, k % 3) for k, x in enumerate((-1.0, -.55, -.1, .3))]
    else:
        for x, z, r in ((-.75, .12, .26), (-.10, .18, .21)):
            for a in np.linspace(0, TAU, 8)[:-1]:
                s.blob((x + r * .42 * math.cos(a), .32 + r * .8, z + r * .42 * math.sin(a)), (r * .52, r * .82, r * .52), 'coral', n=7, k=4)
            s.tube([(x, .32 + r * 1.5, z), (x + .04, .32 + r * 2.0, z)], [.03, .02], 'moss', n=5); face(x, .32 + r * .95, z + r * .93, r * 1.1)
        [s.tube([(x, .3, -.34), (x * .9 + .05, 1.35, -.10)], .016, 'woodt', n=4) for x in (.35, .70, 1.05)]; [s.tube([(x, .3, .30), (x * .9 + .05, 1.35, -.10)], .016, 'woodt', n=4) for x in (.35, .70, 1.05)]; s.tube([(.30, 1.33, -.10), (1.06, 1.33, -.10)], .016, 'woodt', n=4)
        for k in range(8):
            x, y, z = .38 + .10 * k, .55 + .22 * (k % 4), .22 - .32 * ((k % 4) / 3); card(s, [(-.07, 0), (0, .12), (.07, 0), (0, -.05)], 'leaf', at=(x, y, z + .04), rot=(20, k * 30, 0)); s.tube([(x + .05, y, z + .05), (x + .06, y - .16, z + .05)], [.012, .010], 'lime', n=4)


@prop(F, 64)
def PotBench(s):
    """A potting bench: pots in stacks, a heap of earth, seedlings under a glass bell, tools on its back. 2.0 wide, 1.7 high, facing +z. Slots Pot, Leaf."""
    stuff(s); s.box((0, .86, 0), (2.0, .08, .74), 'plank', bevel=.012); s.box((0, .28, 0), (1.8, .05, .62), 'plank'); [s.box((q * .92, .43, e * .30), (.09, .86, .09), 'darky') for q in (-1, 1) for e in (-1, 1)]; s.box((0, 1.30, -.34), (2.0, .80, .05), 'plank'); s.box((0, 1.62, -.24), (1.9, .05, .24), 'wood')
    for x, y, n_ in ((-.75, .90, 4), (-.48, .90, 2), (.30, .31, 3), (.62, .31, 5), (-.6, .31, 2)):
        for k in range(n_):
            with s.at((x, y + .07 * k, .05)):
                s.lathe([(.07, 0), (.105, .15), (.115, .15), (.115, .19)], 'coral', n=8, cap1='dark')
    s.blob((-.05, .90, .02), (.26, .12, .20), 'dark', n=9, k=4); s.box((-.02, 1.0, .10), (.05, .02, .24), 'steel', rot=(-24, 20, 0)); s.lathe([(0, 0)], 'white') if False else None; s.box((.52, .94, .08), (.52, .09, .34), 'dark'); [s.tube([(x, .97, z), (x + .01, 1.09, z)], .008, 'green', n=3) for x in (.36, .52, .68) for z in (-.02, .16)]; [two(s, [(x, 1.08, z), (x + q * .06, 1.13, z + .01), (x + q * .02, 1.07, z)], 'lime') for x in (.36, .52, .68) for z in (-.02, .16) for q in (-1, 1)]
    [pots(s, -.75 + .3 * k, 1.645, -.24, (1, 8, 0, 1, 3, 1)[k]) for k in range(6)]; [s.tube([(x, 1.50, -.30), (x, 1.22, -.30)], .014, 'woodt', n=4) for x in (-.5, -.3, .1, .4)]; [s.slab([(-.05, 0), (.05, 0), (.04, -.14), (0, -.18), (-.04, -.14)], .012, 'steel', c=(x, 1.24, -.30)) for x in (-.5, .1)]; [s.tube([(x + d, 1.22, -.30), (x + d, 1.10, -.30)], .008, 'steel', n=3) for x in (-.3, .4) for d in (-.04, 0, .04)]


@prop(F, 64, n=2)
def DancePlant(s, i):
    """A plant that can't keep still, 1.5 high, in a pot too small for it: 0 a sunflower in dark glasses, 1 three bellflowers, singing. Slots Pot, Leaf, Petal."""
    stuff(s)
    with s.at((0, 0, 0)):
        s.lathe([(.18, 0), (.25, .32), (.29, .33), (.29, .42), (.24, .40)], 'coral', n=10, cap1='dark')
    if i == 0:
        s.tube(bend([(0, .38, 0), (.10, .72, 0), (-.04, 1.0, 0), (.04, 1.22, .02)], 8), [(0, .035), (1, .028)], 'leaf', n=6); [s.spike((.04 + .16 * math.cos(a), 1.28 + .16 * math.sin(a), .04), (.04 + .36 * math.cos(a), 1.28 + .36 * math.sin(a), .02), .075, 'amber', n=4, steps=2, flat=(1, .3)) for a in np.linspace(0, TAU, 14)[:-1]]; s.blob((.04, 1.28, .06), (.19, .19, .08), 'dark', n=11, k=4); [s.box((.04 + q * .075, 1.31, .145), (.12, .075, .02), 'ink', bevel=.012) for q in (-1, 1)]; s.box((.04, 1.33, .145), (.06, .015, .02), 'ink'); s.tube(bend([(-.03, 1.20, .135), (.05, 1.165, .145), (.12, 1.21, .135)], 4), .012, 'white', n=4); [card(s, [(-.08, 0), (-.05, .24), (0, .32), (.05, .24), (.08, 0)], 'leaf', at=(.05 + q * .05, .72 + .08 * q, 0), rot=(0, 0, -q * 70), dome=.02) for q in (-1, 1)]
    else:
        for k, (x, y, m) in enumerate(((-.28, 1.10, 'pink'), (.04, 1.36, 'plum'), (.32, 1.02, 'sky'))):
            P = bend([(x * .15, .38, 0), (x * .3, .8, .02), (x * .8, y + .04, 0), (x * 1.05, y, .10)], 7); s.tube(P, [(0, .024), (1, .016)], 'leaf', n=5)
            with s.at(tuple(P[-1]), (62, 0, 0)):
                s.lathe([(.03, 0), (.07, .06), (.09, .16), (.16, .24)], m, n=10, cap1='char'); s.blob((0, .22, 0), (.04, .03, .04), 'amber', n=6, k=3)
            [s.blob((x * 1.05 + q * .035, y + .01, .205), (.014, .020, .012), 'ink', n=5, k=3) for q in (-1, 1)]
        [card(s, [(-.07, 0), (-.05, .24), (0, .34), (.05, .24), (.07, 0)], 'leaf', at=(.10 * math.cos(a), .40, .10 * math.sin(a)), rot=(38, 90 - math.degrees(a), 0), dome=-.03) for a in (.4, 1.7, 3.0, 4.3, 5.5)]


@prop(F, 64, ground=None)
def StoneStack(s):
    """Five smooth stones, one above another and none of them touching, 1.7 high, a leaf resting on the last. Slot Glow."""
    stuff(s); [(s.blob((x, y, 0), (r, r * .52, r * .84), m, n=10, k=5, rot=(0, 30 * k, 6 * (-1) ** k)), s.ringtube((x, y - r * .62, 0), r * .5, .010, 'glow', n=12, k=3, rot=(90, 0, 0))) for k, (x, y, r, m) in enumerate(((0, .20, .40, 'stone'), (.05, .62, .32, 'tan'), (-.04, .97, .25, 'stone'), (.03, 1.26, .19, 'cream'), (0, 1.49, .13, 'char')))]; card(s, [(-.05, 0), (0, .16), (.05, 0), (0, -.05)], 'leaf', at=(0, 1.60, 0), rot=(90, 20, 0))


@prop(F, 64)
def PopBook(s):
    """A pop-up book as big as a cart, open on the floor: a paper castle, a paper dragon, paper trees, 3.4 wide, 2.4 high, facing +z. Slot Paint (the dragon)."""
    stuff(s)
    for q in (-1, 1):
        s.rings([[(q * x, y, z) for x, y in ((.02, .06), (.5, .22), (1.2, .20), (1.62, .10), (1.62, .04), (.02, .02))][::q] for z in (-1.1, 1.1)], 'page', crease=20)
    s.box((0, .02, 0), (3.4, .05, 2.36), 'leather'); cut = lambda P, m, x, z, y=.18, r=0: s.slab(P, .03, m, c=(x, y, z), rot=(0, r, 0))
    cut([(-.9, 0), (-.9, .9), (-.75, .9), (-.75, .75), (-.6, .75), (-.6, .9), (-.45, .9), (-.45, .7), (.45, .7), (.45, .9), (.6, .9), (.6, .75), (.75, .75), (.75, .9), (.9, .9), (.9, 0)], 'cream', 0, -.45); [cut([(-.17, 0), (-.17, h), (-.24, h), (0, h + .6), (.24, h), (.17, h), (.17, 0)], m, x, -.55 + z) for x, h, m, z in ((-.78, 1.15, 'sky', 0), (.78, 1.0, 'pink', 0), (0, 1.55, 'plum', -.08))]; [s.box((x, y, z), (.11, .18, .02), 'char') for x, y, z in ((-.78, 1.05, -.525), (.78, .95, -.525), (0, 1.35, -.605), (-.3, .55, -.425), (.3, .55, -.425))]; cut(arch_pts(0, .36, 0, .42, 'round', 7), 'dark', 0, -.425)
    [cut([(-.05, 0), (-.05, .2), (-.28, .2), (0, .85), (.28, .2), (.05, .2), (.05, 0)], ('green', 'lime')[k % 2], x, z) for k, (x, z) in enumerate(((-1.3, .1), (-1.0, .45), (1.35, .0), (1.05, .4)))]
    P = [(-.62, 0), (-.40, .22), (-.05, .30), (.15, .62), (.38, .74), (.62, .66), (.42, .56), (.32, .40), (.42, .10), (.25, 0)]; cut(P, 'paint', .1, .30); s.blob((.52, .85, .325), (.025, .025, .01), 'ink', n=5, k=3); [s.spike((.75 + .06 * k, .82 - .02 * k, .30), (.98 + .10 * k, .80 - .08 * k + .1 * (k % 2), .30), .05, ('amber', 'coral')[k % 2], n=4, steps=1, flat=(1, .3)) for k in range(3)]; cut([(0, 0), (.10, .5), (-.22, .72), (-.20, .48), (-.42, .52), (-.32, .30), (-.40, .22)], 'coral', .05, .26, .50); s.slab(crescent(.24), .02, 'gold', c=(1.0, 1.95, -.5)); s.tube([(1.0, .2, -.5), (1.0, 1.75, -.5)], .008, 'rope', n=3)


@prop(F, 64)
def Puppets(s):
    """A puppet theatre, 1.6 wide, 2.1 high, striped, a fox and a knight mid-argument. Facing +z. Slot Fabric."""
    stuff(s); N = 8
    for k in range(N):
        x0, x1 = -.8 + 1.6 * k / N, -.8 + 1.6 * (k + 1) / N; s.box(((x0 + x1) / 2, .48, 0), (x1 - x0, .96, .6), ('cloth', 'wcream')[k % 2])
    s.box((0, .99, .06), (1.76, .07, .80), 'gold', bevel=.015); [s.box((q * .74, 1.45, 0), (.14, .88, .5), 'cloth', bevel=.02) for q in (-1, 1)]; quadz(s, [(-.7, 1.0, -.22), (.7, 1.0, -.22), (.7, 1.9, -.22), (-.7, 1.9, -.22)], 'navy', (0, 0, 1)); s.box((0, 1.45, -.26), (1.6, .9, .04), 'dark'); s.slab([(-.88, 0), (.88, 0), (.80, .12), (.30, .20), (0, .42), (-.30, .20), (-.80, .12)], .50, 'cloth', c=(0, 1.88, 0)); s.slab(star5(.13, 5, .45), .05, 'gold', c=(0, 2.04, .27)); [s.slab(star5(.04, 5, .45), .01, 'glow', c=(x, y, -.20)) for x, y in ((-.4, 1.7), (.35, 1.75), (0, 1.62))]
    s.tube([(-.26, 1.0, .05), (-.24, 1.28, .05)], [(0, .10), (1, .07)], 'wteal', n=7); s.blob((-.23, 1.38, .06), (.10, .09, .09), 'coral', n=8, k=4); s.spike((-.20, 1.36, .12), (-.10, 1.33, .20), .045, 'cream', n=5, steps=1); [s.spike((-.23 + q * .06, 1.44, .05), (-.23 + q * .09, 1.56, .04), .035, 'coral', n=4, steps=1) for q in (-1, 1)]; s.tube([(.26, 1.0, .05), (.25, 1.28, .05)], [(0, .10), (1, .07)], 'steel', n=7); s.lathe([(0, 0)], 'steel') if False else s.blob((.25, 1.38, .06), (.09, .11, .09), 'steel', n=8, k=5); s.box((.25, 1.38, .145), (.10, .02, .02), 'ink'); s.spike((.25, 1.47, .05), (.20, 1.66, .0), .04, 'red', n=5, steps=2); s.tube([(.16, 1.20, .10), (-.02, 1.44, .14)], [.014, .004], 'steel', n=4)


@prop(F, 64)
def Sarcoph(s):
    """A stone box somebody sleeps in, its lid ajar and a green light coming out, a sleeping cat carved on top, 2.4 long along z, .95 high. Slot Glow."""
    stuff(s); s.rings([[(q * w, y, e * l) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, l in ((0, .56, 1.2), (.12, .56, 1.2), (.16, .48, 1.12), (.62, .50, 1.14), (.70, .56, 1.2))], 'stone', crease=20, cap1='glow'); [s.slab(arch_pts(0, .34, 0, .34, 'round', 6), .03, 'char', c=(q * .485, .20, z), rot=(0, 90, 0)) for q in (-1, 1) for z in (-.75, -.25, .25, .75)]
    with s.at((.12, .72, .04), (0, 7, 0)):
        s.rings([[(q * w, y, e * l) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, l in ((0, .56, 1.2), (.09, .56, 1.2), (.17, .44, 1.06))], 'stone', crease=20); s.blob((0, .27, .05), (.24, .16, .52), 'stone', n=9, k=5); s.blob((0, .32, .58), (.15, .13, .15), 'stone', n=8, k=5); [s.spike((q * .08, .42, .56), (q * .12, .54, .54), .045, 'stone', n=4, steps=1) for q in (-1, 1)]; s.tube(bend([(.12, .24, -.42), (.34, .22, -.30), (.32, .22, .10)], 6), [(0, .06), (1, .04)], 'stone', n=6); [s.blob((q * .10, .20, .72), (.05, .04, .09), 'stone', n=6, k=3) for q in (-1, 1)]


@prop(F, 64)
def CandleBank(s):
    """A stand of candles in wrought iron, three tiers bowed like the hem of a robe, fourteen of them, all lit, wax run down everything, and over them a moon with its back to you. 1.5 wide, facing +z. Slot Flame."""
    stuff(s); s.paint('irony', 'metal', C(.24, .22, .28)); s.paint('gilt', 'metal', C(.94, .74, .34)); A = lambda j, u: (.80 - .06 * j) * vec(math.sin(u), 0, .62 * math.cos(u)) + vec(0, .30 + .24 * j, -.28 - .16 * j + .10)
    for j in range(3):
        U = np.linspace(-1.12, 1.12, 9); s.tube([A(j, u) for u in U], .020, 'irony', n=4); s.tube([A(j, u) + (0, -.10 - .03 * math.cos(u * 9), 0) for u in np.linspace(-1.12, 1.12, 13)], .012, 'irony', n=3)
        for q in (-1, 1): e = A(j, q * 1.12); s.tube([e + (q * .055 * math.sin(a), .055 * (1 - math.cos(a)), 0) for a in np.linspace(0, 4.6, 6)], .014, 'gilt', n=3)
        n = 5 - j % 2
        for k in range(n):
            p = A(j, -.98 + 1.96 * k / (n - 1)); h = .12 + .05 * ((k * 3 + j) % 4)
            with s.at(p): s.rings([s.ring((0, y, 0), r, r, 7) for y, r in ((-.02, .015), (.012, .064), (.024, .058))], 'gilt', cap0=False, crease=30); s.tube([(0, .02, 0), (0, .02 + h, 0)], [.036, .030], 'wax', n=6); s.blob((.018, .045, .028), (.034, .05, .026), 'wax', n=5, k=3); s.tube([(0, h + .02, 0), (0, h + .07, 0), (.01, h + .17, 0)], [(0, .012), (.4, .030), (1, .001)], 'flame', n=5)
    for q in (-1, 1): s.tube(bend([(q * .62, 0, .16), (q * .50, .10, .04), (q * .46, .50, -.12), (q * .40, .92, -.30)], 6), [.03, .024, .02, .02, .02, .018, .014], 'irony', n=4); s.blob((q * .64, .035, .17), (.05, .035, .06), 'gilt', n=6, k=3); s.tube(bend([(q * .40, 0, -.42), (q * .36, .5, -.36), (q * .40, .92, -.30)], 3), .018, 'irony', n=4)
    s.tube([(0, 0, -.40), (0, 1.16, -.36)], .022, 'irony', n=5); m = 9; O = [(.26 * math.cos(a), .26 * math.sin(a)) for a in np.linspace(math.radians(145), math.radians(395), m)]; I = [(.215 * math.cos(a), .075 + .215 * math.sin(a)) for a in np.linspace(math.radians(398), math.radians(142), m)]
    s.slab(O + I, .05, 'gilt', c=(0, 1.40, -.36), crease=30); s.blob((0, 1.40, -.36), (.055, .055, .055), 'flame', n=6, k=4)


# ------------------------------------------------------------------ games, books, food, music, beds: the rest of the rooms
@prop(F, 64)
def Booth(s):
    """A curved, buttoned seat round a table for five, 3.4 wide, 1.9 deep, open to +z; the table laid in the middle. Sit at .5. Slots Paint, Glow."""
    stuff(s); A = np.linspace(math.radians(-12), math.radians(192), 13); f = lambda r, a: (r * 1.12 * math.cos(a), -r * math.sin(a)); s.rings([[(*(lambda q: (q[0], y, q[1]))(f(r, a)),) for r, y in ((1.02, 0), (1.02, .40), (1.50, .40), (1.50, 0))] for a in A], 'dark', crease=20); s.rings([[(*(lambda q: (q[0], y, q[1]))(f(r, a)),) for r, y in ((.98, .38), (.97, .48), (1.04, .54), (1.34, .54), (1.34, .38))] for a in A], 'pad', crease=40); s.rings([[(*(lambda q: (q[0], y, q[1]))(f(r, a)),) for r, y in ((1.32, .45), (1.38, .95), (1.42, 1.12), (1.52, 1.14), (1.56, 1.0), (1.54, .10))] for a in A], 'pad', crease=40); s.tube([(lambda q: (q[0], 1.14, q[1]))(f(1.47, a)) for a in A], .055, 'gold', n=6)
    [ball(s, (lambda q: (q[0], .84, q[1]))(f(1.355, a)), .028, 'gold', 5, 3) for a in A[1:-1]]; s.lathe([(.10, .68), (.66, .70), (.68, .74), (.66, .77)], 'wood', n=14, cap1='wood'); s.tube([(0, .02, 0), (0, .70, 0)], [(0, .18), (.15, .07), (.9, .07), (1, .16)], 'darkt', n=8); candle(s, (0, .77, -.05), .18, .035, 'brass'); mug(s, (.30, .77, .16), 'coral', .05, .10); mug(s, (-.34, .77, -.10), 'teal', .05, .10)
    with s.at((-.12, .77, .30)):
        s.lathe([(.06, 0), (.13, .018)], 'white', n=10, cap1='white'); ball(s, (0, .05, 0), (.07, .045, .07), 'amber', 7, 4)


@prop(F, 64)
def Pinball(s):
    """A pinball table with a dragon curled across its back glass, .8 wide, 1.9 high, its player at +z. Slots Paint, Glow."""
    stuff(s); [s.tube([(q * .32, .72, z), (q * .34, 0, z)], .04, 'gold', n=6) for q in (-1, 1) for z in (-.55, .55)]
    with s.at((0, .86, 0), (-5, 0, 0)):
        s.box((0, 0, 0), (.80, .26, 1.4), 'paint', bevel=.03); s.box((0, .135, 0), (.70, .02, 1.28), 'navy'); [(s.lathe([(0, 0)], 'red') if False else s.blob((x, .17, z), (.055, .05, .055), m, n=8, k=4)) for x, z, m in ((-.15, -.30, 'coral'), (.15, -.32, 'amber'), (0, -.12, 'glow'), (-.2, .05, 'sky'), (.2, .08, 'lime'))]; [s.box((q * .11, .16, .42), (.18, .03, .04), 'cream', rot=(0, q * 24, 0)) for q in (-1, 1)]; ball(s, (.05, .165, .22), .028, 'steel', 6, 4); [s.box((q * .36, .165, 0), (.05, .06, 1.34), 'gold') for q in (-1, 1)]; s.tube([(.30, .02, .70), (.30, .02, .82)], .02, 'steel', n=5); ball(s, (.30, .02, .84), .035, 'red', 6, 4)
    s.box((0, 1.50, -.62), (.86, .74, .20), 'paint', bevel=.04); s.box((0, 1.50, -.51), (.72, .60, .02), 'plum'); s.tube(bend([(-.26, 1.32, -.49), (.05, 1.28, -.49), (.24, 1.45, -.49), (.02, 1.60, -.49), (-.18, 1.56, -.49), (-.14, 1.70, -.48)], 11), [(0, .012), (.5, .055), (.9, .045), (1, .06)], 'lime', n=6, flat=(1, .4)); [s.blob((-.36 + .12 * k, 1.90, -.52), .035, 'glow', n=5, k=3) for k in range(7)]


@prop(F, 64, ground=None)
def CardStorm(s):
    """A pack of cards shuffling itself in the air: a ring of them leaping from hand to nobody's hand, 1.6 across. Slot none."""
    stuff(s)
    for k in range(22):
        a = TAU * k / 22; q = .72 + .05 * math.sin(k * 3); y = .34 * abs(math.sin(a * 1.0)) + .02 * (k % 3)
        with s.at((q * math.cos(a), y, .45 * q * math.sin(a)), (40 * math.sin(a * 2), -math.degrees(a), 25 + 60 * math.cos(a))):
            quadz(s, [(-.05, -.075, 0), (.05, -.075, 0), (.05, .075, 0), (-.05, .075, 0)], 'white', (0, 0, 1)); quadz(s, [(-.05, -.075, -.002), (.05, -.075, -.002), (.05, .075, -.002), (-.05, .075, -.002)], ('blue', 'coral')[k % 2], (0, 0, -1)); s.gem((0, 0, .003), .022, .05, ('red', 'ink')[k % 2], n=4)


@prop(F, 64, ground=None)
def ChessAir(s):
    """A game of chess that has left the board: a king, a queen, a horse, a tower and some pawns, about 1.6 across. Slot none."""
    stuff(s)
    for x, y, z, k, m, a in ((-.5, .25, 0, 0, 'cream', 8), (.45, .38, .1, 1, 'char', -10), (0, .05, .3, 2, 'cream', 0), (-.2, .5, -.3, 3, 'char', 12), (.65, -.1, -.2, 4, 'cream', -6), (-.7, -.18, .2, 4, 'char', 16), (.2, -.22, -.1, 4, 'char', 4), (-.25, -.32, .35, 4, 'cream', -12)):
        with s.at((x, y, z), (a, a * 5, a)):
            b = .8 if k == 4 else 1.15; s.lathe([(.075 * b, 0), (.075 * b, .03), (.045 * b, .05), (.032 * b, .14 * b), (.05 * b, .16 * b), (.03 * b, .18 * b)], m, n=9)
            if k == 0:
                s.lathe([(.035, .20), (.06, .30), (.0, .33)], m, n=8); s.box((0, .37, 0), (.02, .09, .02), 'gold'); s.box((0, .375, 0), (.06, .02, .02), 'gold')
            elif k == 1:
                s.lathe([(.03, .20), (.065, .30), (.05, .30)], m, n=8); [ball(s, (.055 * math.cos(q), .32, .055 * math.sin(q)), .016, 'gold', 5, 3) for q in np.linspace(0, TAU, 7)[:-1]]
            elif k == 2:
                s.tube(bend([(0, .18, -.02), (0, .28, -.03), (0, .34, .02), (0, .30, .10)], 6), [(0, .045), (.5, .05), (1, .026)], m, n=6); [s.spike((q * .02, .35, -.01), (q * .03, .41, -.02), .015, m, n=4, steps=1) for q in (-1, 1)]
            elif k == 3:
                s.lathe([(.045, .18), (.05, .28), (.065, .29), (.065, .34)], m, n=8, cap1='dark')
            else:
                ball(s, (0, .19, 0), .042, m, 7, 5)


@prop(F, 64, n=2)
def BookTower(s, i):
    """Books nobody has had time to put away, stacked to the rafters like a spiral stair, 6.2 high: 0 leaning left, 1 leaning right. Slot Glow (a lamp wedged half way)."""
    stuff(s); r = np.random.default_rng(i); y = 0; k = 0; q = 1 if i == 0 else -1
    while y < 6.1:
        h = .085 + .06 * r.random(); w = .62 - .03 * y + .10 * r.random(); a = k * 23 * q; c = pt(.16 + .02 * y, a) + pt(.10 * math.sin(y * .9), 90); s.box((c[0], y + h / 2, c[2]), (w * .72, h, w), 'b%d' % r.integers(0, 7), rot=(0, a + r.uniform(-14, 14), 0)); s.box((c[0] + .012, y + h / 2, c[2]), (w * .70, h * .62, w * .965), 'page', rot=(0, a + r.uniform(-3, 3), 0)) if k % 2 else None; y += h; k += 1
    for h, a in ((1.7, 40), (3.3, 200), (4.8, 330)):
        p = pt(.62, a * q, h); s.box(tuple(p * vec(.85, 1, .85)), (.34, .05, .44), 'b%d' % (int(h) % 7), rot=(0, a * q, 0)); pots(s, p[0], h + .03, p[2], (2, 4, 1)[int(h) % 3])


@prop(F, 64)
def RoundDesk(s):
    """The librarian's desk: a ring of oak with a gap at the back, card drawers all round, lamps and piles of returns on it, 2.0 in radius, 1.1 high; its keeper sits in the middle facing +z. Slots Glow, Paint."""
    stuff(s); A = np.linspace(math.radians(-215), math.radians(35), 15); f = lambda r, a, y: (r * math.cos(a), y, -r * math.sin(a)); s.rings([[f(r, a, y) for r, y in ((1.35, 0), (1.35, 1.0), (1.95, 1.0), (1.95, 0))] for a in A], 'darky', crease=20); s.rings([[f(r, a, y) for r, y in ((1.28, 1.0), (1.28, 1.08), (2.05, 1.08), (2.05, 1.0))] for a in A], 'wood', crease=20)
    for k, a in enumerate(np.linspace(math.radians(-205), math.radians(25), 13)):
        for j in range(3):
            with s.at(f(1.955, a, .20 + .28 * j), (0, math.degrees(a) + 90, 0)):
                s.box((0, .08, 0), (.34, .22, .03), 'wood', bevel=.008); ball(s, (0, .06, .025), .022, 'gold', 5, 3); s.box((0, .12, .018), (.14, .05, .008), 'page')
    [(lambda p: [bk(s, (p[0], 1.08 + .06 * j, p[2]), .20, .06, .27, 'b%d' % ((k + j * 2) % 7), 40 * k + 18 * j) for j in range(2 + k % 3)])(f(1.66, a, 0)) for k, a in enumerate(np.radians((-195, -150, -128, -60, -20, 10)))]
    for a in np.radians((-172, -8)):
        p = f(1.66, a, 1.08); s.tube([p, vec(*p) + vec(0, .30, 0)], .02, 'brass', n=5); s.blob(vec(*p) + vec(0, .36, 0), (.16, .08, .10), 'green', n=8, k=4); s.blob(vec(*p) + vec(0, .32, 0), (.10, .04, .06), 'glow', n=7, k=3)
    p = f(1.62, math.radians(-92), 1.08); s.box(p, (.06, .02, .06), 'gold') if False else None
    with s.at((0, 1.08, 1.62)):
        s.lathe([(.08, 0), (.08, .02), (.03, .03)], 'gold', n=9); s.blob((0, .06, 0), (.06, .05, .06), 'gold', n=8, k=4); ball(s, (0, .115, 0), .014, 'gold', 5, 3)


@prop(F, 64)
def BlanketFort(s):
    """A fort of blankets over chairs and a broom, fairy lights along its ridge, cushions in its mouth, 3.0 wide, 2.0 high, open to +z. Slots Glow, Paint."""
    stuff(s); f = lambda u, v: vec((u - .5) * (2.9 + .5 * abs(v - .5) * 2), 1.95 - 1.9 * abs(v - .5) * 2 * (.92 + .08 * math.sin(u * 14)) + .10 * math.sin(u * math.pi * 3) * (1 - abs(v - .5) * 2), (v - .5) * 2.6); N, M = 9, 8
    for a in range(N):
        for b in range(M):
            if b >= M / 2 and 2 < a < 6:
                continue
            m = ('wplum', 'wcream', 'wteal', 'wcoral', 'wamber')[(a + 2 * b) % 5]; P = [f(a / N, b / M), f((a + 1) / N, b / M), f((a + 1) / N, (b + 1) / M), f(a / N, (b + 1) / M)]; n = vec(0, 1, -1 if b < M / 2 else 1); quadz(s, P, m, n); quadz(s, [p - n * .02 for p in P], 'wnavy', -n)
    s.tube([(-1.6, 1.98, 0), (1.6, 1.98, 0)], .025, 'woodt', n=5); [s.tube([(q * 1.55, 0, z), (q * 1.52, 2.05, 0)], .03, 'woodt', n=5) for q in (-1, 1) for z in (-.3, .3)]; [s.blob((-1.4 + .28 * k, 2.02 - .05 * (k % 2), .06), .035, 'glow', n=5, k=4) for k in range(11)]; [s.sheet(lambda u, v, q=q: vec(q * (.48 + .16 * u + .30 * v), 1.55 - 1.5 * v, .55 + .72 * v + .05 * math.sin(u * 7)), 3, 5, .02, 'wcoral') for q in (-1, 1)]
    [cushion(s, p, .66, .22, .56, m, (0, a, 0)) for p, m, a in (((-.36, .12, .45), 'wsky', 10), ((.38, .12, .30), 'wamber', -20), ((0, .12, -.30), 'wpink', 40), ((0, .28, .05), 'wlime', 12))]; s.slab([(-.02, 0), (.42, -.06), (.36, .10), (.42, .26), (-.02, .22)], .015, 'coral', c=(1.52, 2.12, 0))


@prop(F, 64, n=2)
def Mattresses(s, i):
    """Mattresses: 0 a tower of nine of them with a ladder, 2.2 high, a crown on the pillow, 1 three slung in a heap to jump into, .7 high. 2.2 across. Slot Paint."""
    stuff(s); r = np.random.default_rng(i + 5); n = 9 if i == 0 else 3
    for k in range(n):
        s.box(((.06 if i == 0 else .22) * math.sin(k * 2.2), .12 + .235 * k, (.05 if i == 0 else .18) * math.cos(k * 1.7)), (2.12 - .03 * k, .23, 1.5), ('wcoral', 'wsky', 'wamber', 'wteal', 'wpink', 'wcream', 'wplum')[(k + 3 * i) % 7], rot=(0, r.uniform(-7, 7) if i == 0 else 40 * k, r.uniform(-1.5, 1.5) if i == 0 else 4 - 4 * k), bevel=.075)
    y = .12 + .235 * n
    if i == 0:
        cushion(s, (-.66, y, 0), .52, .24, .66, 'white', (0, 0, -8)); s.blob((.22, y - .02, 0), (.76, .13, .72), 'pad', n=10, k=4, power=3.4); [s.tube([(1.12, 0, z), (1.08, y + .15, z)], .035, 'woodt', n=5) for z in (-.24, .24)]; [s.tube([(1.115 - .004 * k, .26 + .27 * k, -.24), (1.115 - .004 * k, .26 + .27 * k, .24)], .026, 'woodt', n=5) for k in range(8)]
        with s.at((-.64, y + .10, .1), (0, 0, 14)):
            s.lathe([(.12, 0), (.13, .06), (.11, .06)], 'gold', n=9); [s.spike((.12 * math.cos(a), .05, .12 * math.sin(a)), (.15 * math.cos(a), .16, .15 * math.sin(a)), .035, 'gold', n=4, steps=1) for a in np.linspace(0, TAU, 8)[:-1]]
    else:
        [cushion(s, (.6 * math.cos(a), y + .02, .45 * math.sin(a)), .5, .2, .4, m, (0, a * 57, 0)) for a, m in ((.5, 'wpink'), (2.4, 'wlime'), (4.3, 'white'))]


@prop(F, 64)
def SkyEgg(s):
    """A brass egg on claws that shines the night sky on the ceiling, .9 high, stars leaking out of its holes. Slot Glow."""
    stuff(s); [leg(s, (.14 * math.cos(a), .24, .14 * math.sin(a)), (.30 * math.cos(a), 0, .30 * math.sin(a)), .035, 'gold', 'gold') for a in (.5, 2.6, 4.7)]; s.lathe([(.06, .20), (.24, .32), (.28, .50), (.22, .70), (.10, .82), (0, .86)], 'plum', n=12); [s.belt((0, y, 0), q, q, .035, .015, 'gold', n=12) for y, q in ((.33, .245), (.66, .235))]; r = np.random.default_rng(1)
    for k in range(16):
        a = k * 2.4; y = .38 + .32 * ((k * 5) % 16) / 16; q = .275 - .5 * max(0, y - .52) ** 1.4; s.slab(star5(.035 + .015 * (k % 2), 5, .45), .02, 'glow', c=(q * math.cos(a), y, q * math.sin(a)), rot=(0, 90 - math.degrees(a), 0)); k % 2 or s.slab(star5(.04, 5, .45), .012, 'glow', c=((.5 + .05 * k) * math.cos(a), .7 + .06 * k, (.5 + .05 * k) * math.sin(a)), rot=(0, k * 30, 0))


@prop(F, 64)
def Wardrobe(s):
    """A wardrobe with one door open on a sky full of stars, coats hanging in it regardless, 1.8 wide, 2.7 high, facing +z. Slots Paint, Glow."""
    stuff(s); s.box((0, .09, 0), (1.9, .18, .84), 'dark', bevel=.03); [s.box((q * .86, 1.35, 0), (.10, 2.3, .74), 'wood') for q in (-1, 1)]; s.box((0, 1.35, -.35), (1.7, 2.3, .05), 'navy'); s.box((0, .22, 0), (1.7, .08, .74), 'wood'); s.box((0, 2.50, 0), (1.94, .12, .86), 'wood', bevel=.03); s.slab([(-.9, 0), (.9, 0), (.7, .16), (.3, .20), (0, .38), (-.3, .20), (-.7, .16)], .12, 'wood', c=(0, 2.54, .30)); s.slab(crescent(.12), .04, 'gold', c=(0, 2.72, .37)); r = np.random.default_rng(12); [s.slab(star5(.03 + .03 * r.random(), 5, .45), .012, 'glow', c=(r.uniform(-.75, .75), r.uniform(.5, 2.3), -.31)) for _ in range(16)]; s.tube([(-.82, 2.28, .05), (.82, 2.28, .05)], .02, 'brass', n=5)
    for x, m, h in ((-.62, 'wplum', 1.3), (-.40, 'pad', 1.5), (-.16, 'wteal', 1.2), (.05, 'wamber', 1.4)):
        s.sheet(lambda u, v, x=x, h=h: vec(x + .05 * math.sin(v * 6), 2.24 - h * v, .05 + (u - .5) * (.18 + .30 * min(1, v * 2))), 4, 4, .06, m)
    s.box((.44, 1.35, .37), (.84, 2.2, .05), 'pad' if False else 'wood', bevel=.02); s.box((.44, 1.75, .40), (.60, .95, .02), 'paint'); s.box((.44, .75, .40), (.60, .75, .02), 'paint'); s.slab(star5(.16, 5, .45), .02, 'gold', c=(.44, 1.75, .42))
    with s.at((-.84, 0, .37), (0, 112, 0)):
        s.box((-.42, 1.35, 0), (.84, 2.2, .05), 'wood', bevel=.02); [s.box((-.42, y, .03), (.60, h, .02), 'paint') for y, h in ((1.75, .95), (.75, .75))]
    s.box((.35, .30, .10), (.5, .12, .34), 'leather', bevel=.02)


@prop(F, 64)
def TubBath(s):
    """A clawed bath heaped with bubbles, a duck, brass taps, a towel over its side, 1.9 long along x, .8 high (sit at .35). Slot Paint."""
    stuff(s); s.rings([[(l * math.cos(a) + .04 * (y > .6) * math.cos(a), y + (.10 * max(0, math.cos(a)) ** 3 + .10 * max(0, -math.cos(a)) ** 3) * (y > .5), w * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]] for y, l, w in ((.18, .58, .24), (.24, .78, .34), (.45, .90, .42), (.66, .95, .45), (.70, 1.0, .50), (.66, .93, .43))], ['white', 'white', 'white', 'gold', 'gold'], crease=40, cap1='sky'); [leg(s, (q * .55, .24, e * .22), (q * .70, 0, e * .34), .045, 'gold', 'gold') for q in (-1, 1) for e in (-1, 1)]
    r = np.random.default_rng(3); [ball(s, (r.uniform(-.75, .75), .66 + r.uniform(0, .16), r.uniform(-.30, .30)), r.uniform(.07, .16), ('white', 'white', 'sky', 'pink')[k % 4], 7, 4) for k in range(20)]; [ball(s, (.3 + .2 * k, 1.05 + .16 * k, .1 * (-1) ** k), .05 + .02 * (k % 2), 'sky', 6, 4) for k in range(4)]; s.blob((-.25, .90, .12), (.11, .075, .075), 'amber', n=8, k=4); s.blob((-.33, .99, .12), (.055, .055, .05), 'amber', n=7, k=4); s.spike((-.37, .985, .12), (-.43, .98, .12), .025, 'coral', n=4, steps=1)
    s.tube(bend([(.98, .5, 0), (1.05, .95, 0), (.92, 1.08, 0), (.80, .98, 0)], 6), .03, 'brass', n=6); [(s.tube([(1.02, .78, q * .06), (1.02, .78, q * .16)], .02, 'brass', n=5), ball(s, (1.02, .78, q * .18), .035, ('red', 'blue')[q > 0], 6, 4)) for q in (-1, 1)]; s.sheet(lambda u, v: vec(-.62 + .34 * u, .80 - .55 * v if v > .1 else .80, .50 + .03 * math.sin(u * 9)), 5, 4, .02, 'pad')


@prop(F, 64)
def Range(s):
    """A kitchen range: an iron stove with a kettle and a pan on it, a sink full of cups, shelves over it all, 3.2 wide, 2.4 high, facing +z. Slots Paint, Flame."""
    stuff(s); s.box((-.95, .45, 0), (1.2, .90, .72), 'iron', bevel=.03); s.box((-.95, .92, 0), (1.28, .06, .80), 'char', bevel=.015); P = arch_pts(-.95, .62, .24, .34, 'round', 6); quadz(s, [(x, y, .365) for x, y in P], 'ember', (0, 0, 1)); s.tube([(x, y, .37) for x, y in P], .035, 'brass', n=5); [s.tube([(-.95 + d, .28, .39), (-.95 + d, .52, .40)], [(0, .06), (1, .001)], 'flame', n=5) for d in (-.12, .04, .16)]; [ball(s, (-1.35 + .27 * k, .82, .38), .035, 'brass', 6, 4) for k in range(4)]; s.tube([(-1.35, .95, -.22), (-1.35, 2.4, -.24)], .10, 'iron', n=8)
    with s.at((-.72, .95, .05)):
        s.lathe([(.14, 0), (.17, .08), (.10, .22), (.05, .24)], 'pad', n=10, cap1='gold'); s.tube(bend([(.14, .08, 0), (.24, .14, 0), (.26, .22, 0)], 4), [(0, .03), (1, .015)], 'pad', n=5); s.ringtube((0, .26, 0), .11, .014, 'brass', n=10, k=4, arc=180); [s.blob((.29 + .03 * k, .30 + .10 * k, 0), .045 + .012 * k, 'white', n=6, k=3) for k in range(3)]
    with s.at((-1.18, .95, .10)):
        s.lathe([(.15, 0), (.17, .07), (.15, .06)], 'brass', n=10, cap1='amber'); s.tube([(0, .06, .16), (.02, .09, .42)], .016, 'dark', n=4)
    s.box((.78, .43, 0), (2.0, .86, .70), 'plank', bevel=.02); s.box((.78, .90, 0), (2.1, .07, .78), 'wood', bevel=.015); [s.box((x, .42, .36), (.58, .62, .03), 'pad' if False else 'wood', bevel=.012) for x in (.15, .78, 1.41)]; [ball(s, (x + .2, .46, .39), .025, 'brass', 5, 3) for x in (.15, .78, 1.41)]; s.box((1.0, .935, .05), (.72, .03, .46), 'white', bevel=.01); s.box((1.0, .945, .05), (.62, .025, .36), 'sky'); [mug(s, (x, .95, z), m, .05, .10) for x, z, m in ((.85, 0, 'coral'), (1.02, .10, 'white'), (1.16, -.02, 'teal'))]; [ball(s, (.8 + .1 * k, .985, .15 - .06 * (k % 3)), .035, 'white', 5, 3) for k in range(5)]; s.tube(bend([(1.0, .92, -.24), (1.0, 1.28, -.24), (1.0, 1.32, -.04), (1.0, 1.20, .0)], 6), .022, 'brass', n=5)
    [bk(s, (.10, .935, -.05), .22, .05, .28, 'b2', 20)]; s.box((.40, .965, .12), (.34, .02, .24), 'cream', rot=(0, 12, 0)); [ball(s, (.34 + .07 * k, 1.0, .12), (.045, .03, .045), 'tan', 6, 3) for k in range(3)]
    for y in (1.55, 2.05):
        s.box((.70, y, -.22), (2.1, .05, .28), 'wood', bevel=.01); [pots(s, -.18 + .22 * k, y + .03, -.22, (k * 4 + int(y * 3)) % 9) for k in range(9)]


@prop(F, 64)
def Harp(s):
    """A harp taller than you, its pillar a heron, 2.1 high, playing itself. Slot Glow (its strings)."""
    stuff(s); s.box((0, .08, 0), (.5, .16, .9), 'gold', bevel=.04); P = bend([(0, .1, .42), (0, 1.0, .52), (0, 1.75, .44), (0, 2.02, .56), (0, 1.98, .74)], 9); s.tube(P, [(0, .06), (.6, .05), (.85, .06), (1, .03)], 'gold', n=7); s.spike(P[-1], P[-1] + vec(0, -.12, .20), .03, 'amber', n=5, steps=1); [s.blob((q * .04, 2.02, .66), .014, 'ink', n=4, k=3) for q in (-1, 1)]; s.tube(bend([(0, 1.80, .46), (0, 1.62, .15), (0, 1.72, -.20), (0, 1.45, -.46)], 8), [(0, .05), (.5, .06), (1, .05)], 'gold', n=7); s.tube([(0, .12, .34), (0, 1.48, -.46)], [.13, .07], 'wood', n=8, flat=(1, .8)); T = bend([(0, 1.80, .46), (0, 1.62, .15), (0, 1.72, -.20), (0, 1.45, -.46)], 14)
    [s.tube([T[k], (0, .16 + (T[k][2] - .34) * -1.70, T[k][2])], .006, 'glow', n=3) for k in range(1, 13)]; [s.slab(star5(.04, 5, .45), .01, 'glow', c=(.12 * (-1) ** k, .9 + .22 * k, .1 - .1 * k)) for k in range(4)]


@prop(F, 64)
def CelloPair(s):
    """A cello and a fiddle in their stands, bows across them, sheet music between, 1.8 wide, 1.5 high, facing +z."""
    stuff(s)
    def fiddle(k):
        O = [(0, .62), (.17, .60), (.22, .48), (.13, .36), (.14, .28), (.25, .14), (.20, 0), (0, -.05)]; O = O + [(-x, y) for x, y in O[1:-1][::-1]]; s.slab([(x * k, y * k) for x, y in O], .16 * k, 'coral' if k > .7 else 'amber', bulge=.05 * k); s.box((0, .84 * k, .06 * k), (.05 * k, .52 * k, .05 * k), 'ink'); s.tube(bend([(0, 1.10 * k, .05 * k), (0, 1.20 * k, .02), (0, 1.20 * k, .10 * k), (0, 1.14 * k, .10 * k)], 5), .025 * k, 'dark', n=5); [s.box((x * k, .30 * k, .12 * k), (.012 * k, .16 * k, .02), 'ink') for x in (-.08, .08)]; s.box((0, .24 * k, .15 * k), (.14 * k, .04 * k, .02), 'cream'); [s.tube([(x * k, .10 * k, .15 * k), (x * k * .6, 1.08 * k, .10 * k)], .004, 'white', n=3) for x in (-.03, -.01, .01, .03)]; [s.tube([(q * .04 * k, 1.12 * k, .03), (q * .11 * k, 1.13 * k, .03)], .012 * k, 'dark', n=4) for q in (-1, 1)]
    with s.at((-.50, .26, 0), (-10, 14, 0)):
        fiddle(1.05); s.tube([(.30, .1, .22), (-.02, .95, .24)], .010, 'dark', n=4)
    with s.at((.55, .58, .05), (-10, -20, 0)):
        fiddle(.52)
    [s.tube([(x, .60 if x > 0 else .30, -.02), (x + d, 0, e)], .018, 'iron', n=4) for x in (-.5, .55) for d, e in ((-.2, .15), (.2, .15), (0, -.25))]; s.tube([(.05, 0, -.1), (.05, 1.0, -.1)], .015, 'brass', n=4); s.box((.05, 1.12, -.08), (.48, .32, .02), 'brass', rot=(-18, 0, 0)); [s.box((.05 + q * .11, 1.13, -.06), (.20, .27, .01), 'page', rot=(-18, q * 6, 0)) for q in (-1, 1)]


@prop(F, 64)
def DrumKit(s):
    """A full kit: a big drum with a moon on it, toms, a snare, cymbals like suns, 2.0 wide, facing +z; the sticks are up in the air and busy. Slot Paint."""
    stuff(s); s.tube([(0, .48, -.12), (0, .48, .32)], .46, 'pad', n=16); [s.tube([(0, .48, z), (0, .48, z + .05)], .49, 'gold', n=16) for z in (-.12, .30)]; s.tube([(0, .48, .335), (0, .48, .352)], .43, 'white', n=16); s.slab(crescent(.24), .015, 'plum', c=(0, .48, .362))
    for x, y, z, r, h, a in ((-.26, 1.08, .02, .20, .22, 14), (.26, 1.08, .02, .20, .22, 14), (-.72, .62, -.42, .22, .14, 0), (.74, .58, -.36, .28, .36, 0)):
        with s.at((x, y, z), (-a, 0, 0)):
            s.lathe([(r, -h / 2), (r, h / 2)], 'pad', n=12, cap1='white', cap0='white'); [s.belt((0, q * h / 2, 0), r, r, .035, .018, 'gold', n=12) for q in (-1, 1)]
    [s.tube([(x + d, 0, z + e), (x, .52, z)], .016, 'steel', n=4) for x, z in ((-.72, -.42), (.74, -.36)) for d, e in ((-.2, .1), (.2, .1), (0, -.22))]; [s.tube([(q * .10, .92, .05), (q * .24, 1.0, .02)], .02, 'steel', n=4) for q in (-1, 1)]
    for x, y, z, r in ((-.95, 1.42, .10, .32), (.98, 1.52, .05, .36), (-1.05, .95, -.30, .22)):
        s.tube([(x, 0, z), (x, y, z)], .016, 'steel', n=4); [s.tube([(x + d, 0, z + e), (x, .3, z)], .014, 'steel', n=4) for d, e in ((-.18, .1), (.18, .1), (0, -.2))]
        with s.at((x, y, z), (10, 0, 12)):
            s.lathe([(r, 0), (r * .3, .03), (.05, .07)], 'gold', n=14, cap0='gold', cap1='gold')
    s.lathe([(.18, .42), (.20, .46), (.18, .52)], 'pad', n=10, cap1='pad') if False else None
    with s.at((0, 0, -.75)):
        s.lathe([(.20, .46), (.21, .50), (.19, .55)], 'wcoral', n=10, cap0='dark', cap1='wcoral'); [s.tube([(0, .46, 0), (.24 * math.cos(a), 0, .24 * math.sin(a))], .018, 'steel', n=4) for a in (.5, 2.6, 4.7)]
    [s.tube([(q * .30, 1.62, -.34), (q * .16, 1.36, -.02)], [.014, .010], 'woodt', n=5) for q in (-1, 1)]; [s.slab(star5(.05, 5, .45), .012, 'glow', c=(q * .15, 1.30, .02)) for q in (-1, 1)]


@prop(F, 64, n=4)
def EaselPic(s, i):
    """An easel with a picture on the go, 1.9 high, facing +z: 0 a castle at dusk, 1 the sea, 2 a cat, 3 whatever this is. Slot none."""
    stuff(s); [s.tube([(q * .36, 0, .22), (q * .10, 1.75, -.06)], .025, 'woodt', n=5) for q in (-1, 1)]; s.tube([(0, 1.6, -.08), (0, 0, -.55)], .025, 'woodt', n=5); s.box((0, .62, .16), (.92, .05, .12), 'wood', bevel=.01)
    with s.at((0, 1.08, .09), (-9, 0, 0)):
        s.box((0, 0, 0), (.96, .80, .03), 'cream'); q = lambda P, m, z=.02: s.slab(P, .008, m, c=(0, 0, z))
        if i == 0:
            q([(-.44, -.36), (.44, -.36), (.44, .36), (-.44, .36)], 'coral'); q([(-.44, -.36), (.44, -.36), (.44, 0), (-.44, .06)], 'plum', .026); q([(-.20, -.3), (.24, -.3), (.24, .05), (.20, .05), (.20, .16), (.12, .30), (.04, .16), (.04, 0), (-.05, 0), (-.05, .10), (-.11, .2), (-.17, .10), (-.20, .1)], 'navy', .032); s.blob((-.28, .20, .036), (.07, .07, .006), 'amber', n=9, k=3)
        elif i == 1:
            q([(-.44, -.36), (.44, -.36), (.44, .36), (-.44, .36)], 'sky'); [q([(-.44, -.36), (.44, -.36)] + [(.44 - .11 * k, y + .04 * ((k + j) % 2)) for k in range(9)], m, .026 + .006 * j) for j, (y, m) in enumerate(((.02, 'teal'), (-.12, 'blue'), (-.24, 'navy')))]; q([(.05, .05), (.05, .28), (.24, .08)], 'white', .048); q([(-.04, .0), (.26, .0), (.20, -.06), (.02, -.06)], 'red', .048)
        elif i == 2:
            q([(-.44, -.36), (.44, -.36), (.44, .36), (-.44, .36)], 'lime'); q([(-.20, -.36), (.20, -.36), (.24, -.08), (.20, .24), (.09, .10), (-.09, .10), (-.20, .24), (-.24, -.08)], 'char', .026); [s.blob((e * .09, -.02, .034), (.045, .05, .006), 'amber', n=7, k=3) for e in (-1, 1)]; [s.box((e * .09, -.02, .042), (.012, .07, .004), 'ink') for e in (-1, 1)]; s.blob((0, -.10, .036), (.025, .018, .006), 'pink', n=5, k=3)
        else:
            [q([(x + w * math.cos(a), y + w * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]], m, .02 + .006 * k) for k, (x, y, w, n, m) in enumerate(((-.15, .08, .26, 5, 'amber'), (.16, -.08, .24, 3, 'teal'), (.10, .18, .13, 12, 'coral'), (-.22, -.18, .13, 4, 'plum'), (.02, 0, .06, 12, 'ink')))]
    [s.tube([(-.30 + .12 * k, .66, .20), (-.24 + .12 * k, .72, .10)], .012, m, n=4) for k, m in enumerate(('red', 'blue', 'amber'))]


@prop(F, 64)
def PotWheel(s):
    """A potter's wheel, a vase rising on it with nobody's hands round it, a stool, a bucket of slip, shelves' worth of failures at its feet. 1.4 across. Slot Paint."""
    stuff(s); s.lathe([(.50, 0), (.52, .08), (.44, .10)], 'plank', n=12, cap1='plank'); s.tube([(0, .1, 0), (0, .62, 0)], .05, 'iron', n=6); [s.tube([(.42 * math.cos(a), .06, .42 * math.sin(a)), (.30 * math.cos(a), .62, .30 * math.sin(a))], .035, 'darkt', n=5) for a in (.5, 2.1, 3.6, 5.2)]; s.lathe([(.36, .62), (.38, .66), (.36, .70)], 'wood', n=14, cap1='wood'); s.lathe([(.13, .70), (.17, .80), (.10, .96), (.09, 1.06), (.15, 1.14), (.13, 1.14)], 'coral', n=12, cap1='dark'); s.tube(bend([(.20, 1.0, .05), (.26, 1.12, .12), (.14, 1.28, .14), (.0, 1.24, .20)], 6), [(0, .002), (.5, .02), (1, .002)], 'glow', n=4)
    with s.at((.86, 0, .10)):
        s.lathe([(.15, 0), (.18, .28), (.17, .28)], 'plank', n=10, cap1='tan'); s.belt((0, .20, 0), .175, .175, .03, .012, 'iron', n=10)
    [(lambda x, z, a, m: s.lathe([(0, 0)], m) if False else s.blob((x, .10, z), (.13, .10, .11), m, n=8, k=4, rot=(0, a, 14)))(x, z, a, m) for x, z, a, m in ((-.72, .30, 20, 'coral'), (-.80, -.05, 60, 'tan'))]
    with s.at((0, 0, .95)):
        s.lathe([(.18, .44), (.19, .48), (.17, .50)], 'wood', n=10, cap1='wood', cap0='wood'); [s.tube([(.10 * math.cos(a), .45, .10 * math.sin(a)), (.20 * math.cos(a), 0, .20 * math.sin(a))], .02, 'woodt', n=4) for a in (.5, 2.6, 4.7)]


@prop(F, 64)
def Decks(s):
    """A disc jockey's desk grown out of a music box: two platters, a horn like a lily, sliders, lights along its front, 2.4 wide, 1.1 high; whoever plays stands at -z. Slots Paint, Glow."""
    stuff(s); s.box((0, .5, 0), (2.4, 1.0, .74), 'navy', bevel=.04); s.box((0, 1.02, 0), (2.5, .08, .84), 'gold', bevel=.02); [s.slab(star5(.16, 5, .45), .03, ('glow', 'paint')[k % 2], c=(-.9 + .45 * k, .52 + .10 * (k % 2), .385)) for k in range(5)]; [s.box((-1.05 + .15 * k, .10 + .02 * (k % 2), .38), (.09, .05 + .03 * (k % 3), .02), 'glow') for k in range(15)]
    for q in (-1, 1):
        with s.at((q * .72, 1.06, 0)):
            s.lathe([(.30, 0), (.31, .03), (.29, .035)], 'ink', n=16, cap1='ink'); s.lathe([(.10, .035), (.10, .042)], ('coral', 'sky')[q > 0], n=10, cap1=('coral', 'sky')[q > 0]); s.tube([(.32, .06, -.22), (.30, .08, .05), (.16, .06, .12)], .012, 'steel', n=4)
    [s.box((-.24 + .12 * k, 1.075, -.05), (.02, .02, .36), 'ink') for k in range(5)]; [s.box((-.24 + .12 * k, 1.09, -.15 + .07 * ((k * 3) % 5)), (.06, .03, .05), ('red', 'lime', 'amber', 'sky', 'pink')[k]) for k in range(5)]; s.tube(bend([(.0, 1.05, .28), (0, 1.35, .30), (.05, 1.65, .20), (.16, 1.85, .34)], 7), [(0, .04), (.6, .06), (.85, .15), (1, .30)], 'gold', n=9, cap1='plum')


@prop(F, 64)
def Shaker(s):
    """A drink mixing itself: two bottles tipping, a shaker jumping, a glass filling with evening, on a tray, .8 across, .9 high. Its foot at y 0. Slot Glow (the drink)."""
    stuff(s); s.lathe([(.34, 0), (.38, .02), (.40, .04), (.37, .03)], 'gold', n=14, cap1='gold')
    with s.at((0, .03, .08)):
        s.lathe([(.07, 0), (.07, .008), (.012, .02), (.012, .12), (.05, .15), (.10, .24), (.095, .24)], 'glass', n=9, cap1='glow'); ball(s, (.06, .27, 0), .025, 'red', 6, 4); s.tube([(-.03, .22, 0), (.08, .40, .02)], .006, 'pink', n=4)
    for q, m in ((-1, 'green'), (1, 'plum')):
        with s.at((q * .26, .62, .08), (0, 0, q * 118)):
            s.lathe([(.055, -.16), (.065, -.12), (.065, .06), (.025, .13), (.025, .20)], m, n=8, cap0=m)
        s.tube(bend([(q * .09, .52, .08), (q * .04, .44, .08), (q * .02, .30, .08)], 4), .010, 'glow', n=4)
    with s.at((0, .78, -.12), (0, 0, 24)):
        s.lathe([(.06, -.12), (.08, .06), (.07, .12), (.03, .17), (.03, .20)], 'steel', n=9, cap0='steel', cap1='steel')
    [s.slab(star5(.035, 5, .45), .01, 'glow', c=(.2 * math.sin(k * 2.2), .5 + .09 * k, .16 * math.cos(k * 1.7))) for k in range(6)]


@prop(F, 64)
def SweetWall(s):
    """A wall of sweets: jars of every colour, lollipops in tins, a chocolate fountain on the counter, a pair of scales. 3.0 wide, 2.8 high, facing +z. Slot Paint."""
    stuff(s); s.box((0, .46, .10), (3.0, .92, .62), 'pad' if False else 'paint', bevel=.03); s.box((0, .95, .10), (3.1, .07, .72), 'white', bevel=.015); s.box((0, 1.85, -.28), (3.0, 1.9, .06), 'wcream'); [s.box((q * 1.5, 1.85, -.14), (.08, 1.9, .34), 'white') for q in (-1, 1)]
    for j, y in enumerate((1.40, 1.90, 2.40)):
        s.box((0, y, -.12), (2.9, .05, .30), 'white')
        for k in range(10):
            m = ('coral', 'amber', 'lime', 'sky', 'plum', 'pink', 'teal')[(k * 3 + j * 2) % 7]
            with s.at((-1.30 + .29 * k, y + .025, -.12)):
                s.lathe([(.08, 0), (.095, .03), (.095, .22), (.06, .26)], m, n=8, cap1='white'); s.lathe([(.07, .26), (.07, .31)], 'gold', n=8, cap1='gold')
    s.slab([(-1.6, 0), (1.6, 0), (1.45, .16), (.5, .22), (0, .44), (-.5, .22), (-1.45, .16)], .10, 'paint', c=(0, 2.82, -.10)); s.slab(star5(.13, 5, .45), .04, 'gold', c=(0, 3.02, -.02))
    with s.at((-.95, .985, .14)):
        s.lathe([(.18, 0), (.20, .06), (.05, .08), (.05, .16), (.14, .20), (.15, .24), (.04, .25), (.04, .34), (.09, .37), (.03, .44)], 'leather', n=12)
    for x, a in ((.0, 0), (.32, 1)):
        with s.at((x, .985, .16)):
            s.lathe([(.08, 0), (.09, .16)], ('teal', 'coral')[a], n=9, cap1='dark')
        [(s.tube([(x + .03 * math.cos(t), 1.10, .16 + .03 * math.sin(t)), (x + .10 * math.cos(t), 1.36, .16 + .10 * math.sin(t))], .007, 'white', n=3), s.tube([(x + .10 * math.cos(t), 1.40, .15 + .10 * math.sin(t)), (x + .10 * math.cos(t), 1.40, .175 + .10 * math.sin(t))], .055, ('pink', 'amber', 'lime', 'sky')[k % 4], n=9)) for k, t in enumerate((.4, 2.0, 3.6, 5.2))]
    s.tube([(.95, .985, .14), (.95, 1.35, .14)], .02, 'brass', n=5); s.tube([(.70, 1.33, .14), (1.20, 1.38, .14)], .014, 'brass', n=4); [(s.lathe([(0, 0)], 'brass') if False else s.blob((x, y, .14), (.12, .025, .12), 'brass', n=9, k=3), [s.tube([(x + d, y, .14), (x * .999, y + .26, .14)], .004, 'brass', n=3) for d in (-.10, .10)]) for x, y in ((.70, 1.08), (1.20, 1.13))]
    [s.tube([(q * 1.42, .1, .43), (q * 1.42, .86, .43)], .05, ('white', 'red')[k % 2], n=7) for q in (-1, 1) for k in (0,)]


@prop(F, 64, n=2)
def PetHouse(s, i):
    """Where the pets live: 0 a tree of nests and boxes with an owl, a cat and a lizard in it, 2.6 high, 1 a glass bowl on a stand with three star-fish swimming round a castle, 1.7 high. Slots Paint, Leaf, Glow."""
    stuff(s)
    if i == 0:
        s.lathe([(.55, 0), (.52, .08), (.2, .10)], 'plank', n=12, cap1='wteal'); s.tube(bend([(0, .05, 0), (.10, .8, 0), (-.06, 1.6, .04), (.04, 2.3, 0)], 8), [(0, .14), (1, .07)], 'bark', n=8); [s.tube([(0, y, 0), p], [.06, .04], 'bark', n=6) for y, p in ((.9, (.55, 1.05, .1)), (1.35, (-.55, 1.5, .1)), (1.9, (.42, 2.05, -.1)))]
        for x, y, z in ((.60, 1.06, .10), (-.60, 1.52, .10), (.02, 2.32, 0)):
            with s.at((x, y, z)):
                s.lathe([(.14, 0), (.25, .08), (.27, .14), (.21, .11)], 'tan', n=11, cap1='wcoral')
        with s.at((.60, 1.17, .10)):               # a cat
            s.blob((0, .08, 0), (.19, .11, .15), 'amber', n=9, k=5); s.blob((.10, .16, .11), (.10, .085, .085), 'amber', n=8, k=5); [s.spike((.10 + q * .05, .22, .10), (.10 + q * .07, .30, .09), .03, 'amber', n=4, steps=1) for q in (-1, 1)]; s.tube(bend([(-.14, .08, .05), (-.20, .06, .16), (-.02, .05, .19)], 5), [(0, .04), (1, .02)], 'amber', n=5); [s.box((.10 + q * .035, .165, .19), (.025, .006, .006), 'ink') for q in (-1, 1)]
        with s.at((-.60, 1.62, .10)):              # an owl
            s.blob((0, .14, 0), (.12, .17, .11), 'tan', n=9, k=5); s.blob((0, .14, .05), (.08, .12, .07), 'cream', n=8, k=4); [s.blob((q * .05, .24, .09), (.045, .045, .02), 'white', n=7, k=3) for q in (-1, 1)]; [s.blob((q * .05, .24, .11), .018, 'ink', n=5, k=3) for q in (-1, 1)]; s.spike((0, .21, .10), (0, .17, .14), .02, 'amber', n=4, steps=1); [s.spike((q * .06, .28, .03), (q * .09, .36, .02), .03, 'tan', n=4, steps=1) for q in (-1, 1)]
        s.tube(bend([(-.02, 2.44, .12), (.12, 2.46, .10), (.18, 2.44, -.06), (.05, 2.46, -.14), (-.14, 2.44, -.10), (-.26, 2.30, .02), (-.28, 2.05, .06)], 10), [(0, .05), (.2, .045), (.6, .04), (1, .006)], 'lime', n=6); s.blob((-.06, 2.48, .14), (.07, .045, .055), 'lime', n=7, k=4); [s.blob((-.08, 2.51, .14 + q * .035), .014, 'ink', n=4, k=3) for q in (-1, 1)]; [card(s, [(-.09, 0), (0, .16), (.09, 0), (0, -.06)], 'leaf', at=p, rot=(20 * k, 60 * k, 0)) for k, p in enumerate(((.32, 1.05, .16), (-.3, 1.48, -.06), (.3, 2.02, .06), (.45, 2.1, -.12)))]; s.box((-.12, .30, .32), (.44, .40, .36), 'pad', bevel=.02); quadz(s, [(-.12 + x, .28 + y, .505) for x, y in ((-.10, -.12), (.10, -.12), (.10, .04), (0, .12), (-.10, .04))], 'ink', (0, 0, 1))
    else:
        s.lathe([(.34, 0), (.30, .06), (.10, .10), (.08, .62), (.26, .74), (.30, .80)], 'gold', n=12); s.lathe([(.22, .80), (.44, .98), (.50, 1.22), (.40, 1.46), (.30, 1.52)], 'sky', n=14, cap1='white') if False else [s.ringtube((0, 1.18, 0), .48, .012, 'white', n=18, k=3, rot=(0, a, 0)) for a in (0, 60, 120)]; s.ringtube((0, 1.52, 0), .32, .02, 'white', n=16, k=4, rot=(90, 0, 0)); s.lathe([(.43, 1.36), (.40, 1.37)], 'sky', n=14, cap1='sky'); s.blob((0, .84, 0), (.32, .10, .32), 'tan', n=10, k=4); s.box((.02, 1.0, 0), (.12, .28, .12), 'pink'); s.spike((.02, 1.13, 0), (.02, 1.32, 0), .10, 'plum', n=6, steps=1); [s.tube(bend([(x, .88, z), (x + .04, 1.02, z), (x - .02, 1.2, z)], 4), [(0, .025), (1, .004)], 'green', n=4) for x, z in ((-.20, .05), (.22, -.08), (-.08, -.2))]
        for k, (a, y) in enumerate(((.4, 1.18), (2.5, 1.06), (4.4, 1.28))):
            s.slab(star5(.085, 5, .5), .05, ('coral', 'amber', 'lime')[k], c=(.30 * math.cos(a), y, .30 * math.sin(a)), rot=(0, 90 - math.degrees(a), 12 * k), bulge=.02); [s.blob((.33 * math.cos(a) + q * .02 * math.sin(a), y + .01, .33 * math.sin(a) - q * .02 * math.cos(a)), .010, 'ink', n=4, k=3) for q in (-1, 1)]


@prop(F, 64)
def ScopeSmall(s):
    """A brass telescope on three legs, for whoever's next, 1.6 high, looking up and out along +z."""
    stuff(s); [s.tube([(0, 1.05, 0), (.42 * math.cos(a), 0, .42 * math.sin(a))], [.03, .022], 'woodt', n=5) for a in (.5, 2.6, 4.7)]; ball(s, (0, 1.08, 0), .07, 'brass', 7, 4); d = vec(0, .42, 1); d = d / np.linalg.norm(d); [s.tube([vec(0, 1.16, 0) + d * a, vec(0, 1.16, 0) + d * b], r, m, n=10) for a, b, r, m in ((-.42, -.10, .045, 'brass'), (-.12, .30, .065, 'leather'), (.28, .72, .085, 'brass'))]; [s.tube([vec(0, 1.16, 0) + d * a, vec(0, 1.16, 0) + d * (a + .03)], r, 'gold', n=10) for a, r in ((-.13, .075), (.27, .098), (.70, .100))]; s.blob(vec(0, 1.16, 0) + d * .725, (.075, .075, .03), 'sky', n=8, k=3)


@prop(F, 64)
def GlobeBig(s):
    """A globe of somewhere that isn't here, .7 in radius in a brass meridian, islands in relief, a ship sailing round it, 1.9 high."""
    stuff(s); [leg(s, (.30 * math.cos(a), .42, .30 * math.sin(a)), (.62 * math.cos(a), 0, .62 * math.sin(a)), .05) for a in (.4, 1.97, 3.54, 5.1)]; s.belt((0, 1.06, 0), .80, .80, .09, .05, 'wood', n=20); [s.tube([(.62 * math.cos(a) * .8, .38, .62 * math.sin(a) * .8), (.80 * math.cos(a), 1.02, .80 * math.sin(a))], .035, 'darkt', n=5) for a in (.4, 1.97, 3.54, 5.1)]; s.ringtube((0, 1.06, 0), .80, .025, 'brass', n=22, k=4)
    with s.at((0, 1.06, 0), (0, 0, 20)):
        s.blob((0, 0, 0), .70, 'teal', n=16, k=10); r = np.random.default_rng(8)
        for k in range(13):
            a, b = r.uniform(0, TAU), r.uniform(-1.1, 1.1); c = vec(math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)); s.blob(c * .665, (.13 + .09 * r.random(), .11, .13 + .09 * r.random()), ('lime', 'tan', 'green', 'cream')[k % 4], n=7, k=4)
        [s.tube([(0, q * .68, 0), (0, q * .84, 0)], .03, 'brass', n=6) for q in (-1, 1)]
    s.slab([(-.07, 0), (.07, 0), (.05, -.035), (-.05, -.035)], .05, 'dark', c=(.35, 1.72, .40)); s.slab([(0, 0), (0, .14), (.07, .02)], .012, 'white', c=(.35, 1.72, .40))


# ------------------------------------------------------------------ out of doors, and overhead
@prop(F, 128, ground=None)
def SkyWhale(s):
    """A whale as big as a hall, 26 long, that goes round the castle all night: stars along its belly, a lantern-lit village on its back, nose to +z. Slot Glow."""
    stuff(s); Z = [(12.8, .5, .5, -.2), (11.6, 2.4, 1.9, -.1), (9.0, 3.9, 3.3, 0), (5.0, 4.4, 3.9, .1), (0, 3.9, 3.5, .2), (-4.6, 2.6, 2.3, .5), (-8.4, 1.3, 1.2, .9), (-11.2, .6, .5, 1.3)]; s.rings([[(w * math.cos(t), h * math.sin(t) * (1 if math.sin(t) > 0 else .86) + y, z) for t in np.linspace(0, TAU, 17)[:-1]] for z, w, h, y in Z], ['blue', 'blue', 'blue', 'navy', 'blue', 'navy', 'navy'], crease=45)
    [s.tube(bend([(x, -2.6 + .3 * abs(x), 11.0 - abs(x) * .4), (x * 1.12, -3.35 + .35 * abs(x), 6), (x, -2.9 + .3 * abs(x), 0)], 7), .10, 'sky', n=4) for x in np.linspace(-2.6, 2.6, 7)]
    for q in (-1, 1):
        s.slab([(0, 1.0), (2.4, .4), (5.2, -1.8), (4.4, -2.0), (1.8, -1.4), (0, -1.0)] if q > 0 else [(0, 1.0), (-2.4, .4), (-5.2, -1.8), (-4.4, -2.0), (-1.8, -1.4), (0, -1.0)], .34, 'navy', c=(q * 3.6, -1.1, 5.4), rot=(78, 0, q * -16)); s.slab([(0, .8), (q * 2.4, .2), (q * 4.4, -2.2), (q * 2.2, -1.5), (0, -1.1)], .30, 'navy', c=(0, 1.35, -11.2), rot=(80, 0, 0)); s.blob((q * 3.45, .35, 9.2), (.22, .42, .42), 'white', n=8, k=5); s.blob((q * 3.62, .35, 9.35), (.12, .26, .24), 'ink', n=7, k=4); s.tube(bend([(q * 1.4, -1.0, 12.0), (q * 3.0, -1.1, 10.2), (q * 3.8, -.5, 8.4)], 6), .09, 'navy', n=4)
        [s.slab(star5(.24 + .10 * (k % 3), 5, .45), .08, 'glow', c=(q * (4.35 - .035 * (5 - z_) ** 2 if z_ > -2 else 3.0 + .33 * z_ * .7), -.9 + .55 * math.sin(k * 2.3), z_), rot=(0, 90, k * 20)) for k, z_ in enumerate(np.linspace(8, -6, 9))]
    # the village
    s.blob((0, 3.55, 2.0), (3.0, .75, 5.4), 'moss', n=12, k=4)
    for x, z, w, h, m, r in ((-1.1, 4.6, 1.2, 1.0, 'cream', 'coral'), (1.0, 3.2, 1.3, 1.3, 'cream', 'plum'), (-.9, 1.4, 1.1, .9, 'tan', 'teal'), (.9, .2, 1.0, 1.0, 'cream', 'coral'), (0, 5.8, .9, 1.9, 'cream', 'plum')):
        s.box((x, 4.1 + h / 2, z), (w, h, w), m); s.rings([[(x - w * .7, 4.1 + h, zz), (x, 4.1 + h + w * .8, zz), (x + w * .7, 4.1 + h, zz)] for zz in (z - w * .62, z + w * .62)], r, crease=20); s.box((x, 4.1 + h * .45, z + w / 2 + .01), (w * .26, h * .5, .04), 'dark'); [s.box((x + e * w * .32, 4.1 + h * .62, z + w / 2 + .01), (w * .16, w * .2, .05), 'glow') for e in (-1, 1)]; s.box((x + w / 2 + .01, 4.1 + h * .6, z), (.05, w * .24, w * .2), 'glow')
    [(s.tube([(x, 4.1, z), (x, 4.9, z)], .07, 'bark', n=5), clump(s, (x, 5.3, z), .62, 'petal', n=8, b=5)) for x, z in ((-1.9, 3.0), (1.9, 1.5), (-.2, -1.2), (1.9, 4.7))]; [s.gem((1.6 * math.sin(k * 1.9), 5.6 + .4 * math.cos(k), -1.5 + k * .9), .16, .44, 'glow', n=6) for k in range(9)]; s.tube(bend([(0, 3.6, -3.6), (.2, 5.8, -4.0), (-.5, 7.2, -4.4)], 6), [(0, .10), (1, .5)], 'white', n=7)


@prop(F, 32, ground=None)
def Comet(s):
    """A falling star with a long tail, head to +z, 6 long. Slot Glow."""
    stuff(s); s.slab(star5(.55, 5, .45), .24, 'glow', bulge=.08); [s.tube(bend([(x, y, -.1), (x * 1.5, y * 1.5, -2.4), (x * .4, y * .4, -l)], 7), [(0, .20), (.4, .13), (1, .002)], m, n=4) for x, y, l, m in ((0, 0, 6.0, 'glow'), (.22, .12, 4.4, 'white'), (-.22, .10, 4.8, 'glow'), (.02, -.24, 4.0, 'white'))]; [s.slab(star5(.10, 5, .45), .04, 'glow', c=(.3 * math.sin(k * 2.2), .3 * math.cos(k * 1.7), -1.4 - .7 * k)) for k in range(5)]


@prop(F, 64)
def Laundry(s):
    """A washing line between two posts, 4.4 long: robes, odd socks, a pair of long johns, somebody's tapestry. 2.4 high."""
    stuff(s); [(s.tube([(q * 2.2, 0, 0), (q * 2.24, 2.4, 0)], [.07, .05], 'woodt', n=6), s.tube([(q * 2.24, 2.3, -.35), (q * 2.24, 2.3, .35)], .04, 'woodt', n=5)) for q in (-1, 1)]; y = lambda x: 2.28 - .26 * (1 - (x / 2.24) ** 2); s.tube([(x, y(x), 0) for x in np.linspace(-2.24, 2.24, 11)], .010, 'rope', n=3)
    for x, w, h, m in ((-1.75, .62, .95, 'wplum'), (-.95, .72, .60, 'wcream'), (.18, .56, 1.0, 'wteal'), (1.55, .74, .52, 'wcoral')):
        s.sheet(lambda u, v, x=x, w=w, h=h: vec(x + (u - .5) * w * (1 + .16 * v), y(x + (u - .5) * w) - h * v, .10 * math.sin(v * 3 + x) * v + .03 * math.sin(u * 9)), 5, 4, .015, m)
    for x, m in ((-.42, 'wsky'), (-.26, 'wamber'), (.68, 'wpink'), (.84, 'wsky')):
        s.tube([(x, y(x), 0), (x + .01, y(x) - .22, .02), (x + .08, y(x) - .30, .03)], [.045, .042, .035], m, n=5)
    [s.box((x, y(x) + .02, 0), (.025, .09, .03), 'tan') for x in (-2.0, -1.5, -1.28, -.62, -.42, -.26, -.05, .42, .68, .84, 1.24, 1.86)]


@prop(F, 64, ground=None)
def PaperBoat(s):
    """A paper boat with a candle in it, .7 long, for the canal at night. Slots Paint, Glow."""
    stuff(s); [two(s, [(0, .0, .36), (q * .15, .02, .0), (0, .0, -.36), (0, .16, -.40), (q * .19, .13, 0), (0, .16, .40)][0:3] + [(0, .16, -.40), (q * .19, .13, 0), (0, .16, .40)], 'paint') for q in (-1, 1)]; two(s, [(0, .02, .30), (.13, .03, 0), (0, .02, -.30), (-.13, .03, 0)], 'paint'); [two(s, [(q * .02, .06, .20), (q * .02, .34, 0), (q * .02, .06, -.20)], 'white') for q in (-1, 1)] if False else None; s.tube([(0, .03, 0), (0, .20, 0)], .035, 'wax', n=6); s.tube([(0, .20, 0), (0, .25, 0), (.01, .36, 0)], [(0, .012), (.4, .034), (1, .001)], 'glow', n=5)


@prop(F, 64, ground=None)
def StarFount(s):
    """Stars going up in a spray and coming down again, 3.4 high, 3 across, from y 0. Slot Glow."""
    stuff(s)
    for k in range(9):
        a = TAU * k / 9 + .2; q = 1.1 + .4 * (k % 3); h = 3.3 - .5 * (k % 3); P = bend([(0, 0, 0), (.32 * q * math.cos(a), h, .32 * q * math.sin(a)), (q * math.cos(a), .15 * h, q * math.sin(a))], 8); s.tube(P, [(0, .03), (.5, .022), (1, .002)], 'glow', n=3); [s.slab(star5(.075 + .03 * (j % 2), 5, .45), .02, 'glow', c=tuple(P[j] + vec(.05 * (-1) ** j, .06, 0)), rot=(0, k * 40 + j * 30, j * 20)) for j in (2, 3, 5, 7)]


@prop(F, 64, ground=None)
def Spill(s):
    """One pool overflowing into the next: water over a lip of stones, 1.2 down and 3.0 along +z, 1.5 wide. Tile Water, slot Rock."""
    stuff(s); f = lambda u, x: vec(x * (1 + .25 * u) + .12 * math.sin(u * 7), .04 - (1.12 * min(1, max(0, (u - .22) / .22)) ** 1.6), -.4 + 3.4 * u); N = 14; U = np.linspace(0, 1, N + 1)
    for a, b in zip(U, U[1:]):
        for x0, x1 in ((-.75, 0), (0, .75)):
            quadz(s, [f(a, x0), f(a, x1), f(b, x1), f(b, x0)], 'twater', (0, 1, .4))
    r = np.random.default_rng(5); [s.blob(f(u, q * (.86 + .1 * r.random())) + vec(0, -.05, 0), (.22 + .10 * r.random(), .20, .24), 'rock', n=7, k=4) for u in np.linspace(0, 1, 9) for q in (-1, 1)]; [s.blob(f(.46, x) + vec(0, .03, .05), (.16, .10, .12), 'white', n=6, k=3) for x in (-.55, -.18, .2, .55)]


@prop(F, 64, n=4, ground=None)
def Meadow(s, i):
    """A patch of meadow to walk through, 3.6 across: long grass, clover and flowers, few triangles. Slots Tuft, Petal."""
    stuff(s); r = np.random.default_rng(i + 60)
    for k in range(26):
        a, q = r.uniform(0, TAU), 1.75 * math.sqrt(r.random()); x, z = q * math.cos(a), q * math.sin(a); h = r.uniform(.14, .34); b = r.uniform(0, TAU); dx, dz = .05 * math.cos(b), .05 * math.sin(b); t = (x + r.uniform(-.09, .09), h, z + r.uniform(-.09, .09)); quadz(s, [(x - dx, 0, z - dz), (x + dx, 0, z + dz), t], 'tuft', (-dz, 0, dx)); quadz(s, [(x - dx, 0, z - dz), (x + dx, 0, z + dz), t], 'tuft', (dz, 0, -dx))
    for k in range(11):
        a, q = r.uniform(0, TAU), 1.6 * math.sqrt(r.random()); x, z = q * math.cos(a), q * math.sin(a); h = r.uniform(.16, .32); w = r.uniform(.05, .085); s.tube([(x, 0, z), (x + .02, h, z)], .006, 'tuft', n=3); m = ('petal', 'white', 'petal', 'amber')[k % 4]
        for e in range(4):
            b = e * TAU / 4 + k; quadz(s, [(x + .02, h, z), (x + .02 + w * math.cos(b - .5), h + .02, z + w * math.sin(b - .5)), (x + .02 + w * 1.5 * math.cos(b), h + .035, z + w * 1.5 * math.sin(b)), (x + .02 + w * math.cos(b + .5), h + .02, z + w * math.sin(b + .5))], m, (0, 1, 0))
        s.blob((x + .02, h + .012, z), (.020, .014, .020), 'amber' if m != 'amber' else 'dark', n=5, k=3)
