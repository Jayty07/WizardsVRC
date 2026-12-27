"""World 3's hub, part 5 (family Bigdig): its machines and its trades. Things face +z unless it says otherwise."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_archrock4 import cushion
from props_bigdig import F, TAU, dish, gear, lining, helix, horn, lattice, mats, pipe_rail
from props_bigdig2 import gauge, lampy, lit, port, wheel
from props_bigdig4 import BACK, _at, bolts, bottle, goblin_crate, mug, tin
from psxkit.paint import C
from psxkit.sculpt import bend, curve, lerp, vec


def front(s, z=0.0):
    """Draw what faces -z on something that faces +z: its face at z."""
    return s.at((0, 0, z), BACK)


# ------------------------------------------------------------------ where you arrive
@prop(F, 64, ground=None)
def KeyEngine(s):
    """The machine that keeps the keys to the houses round the rim: a slate in the middle (its middle 1.98 up, its face at z .02, 2.4 x 1.78), racks of keys either side, a hopper, a bell, cogs that turn over what's free. 6 across, 4 high. Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 8); s.box((0, .50, -.42), (5.6, 1.0, .84), 'enam', bevel=.05); s.box((0, .10, -.38), (5.9, .20, 1.0), 'iron'); s.box((0, 1.98, -.28), (5.6, 2.1, .52), 'enam', bevel=.05); s.box((0, 1.98, -.02), (2.62, 2.0, .04), 'night'); s.box((0, .98, .10), (5.2, .08, .36), 'plank', bevel=.02)
    for a, b, w, h in ((0, 3.02, 2.84, .12), (0, .94 + .06, 2.84, .10), (-1.36, 2.0, .12, 2.1), (1.36, 2.0, .12, 2.1)):
        s.box((a, b, .03), (w, h, .12), 'brass')
    for q in (-1, 1):                           # racks: hooks, and what hangs on them
        s.box((q * 2.10, 2.02, -.01), (1.16, 1.74, .04), 'enam2'); [s.box((q * 2.10, y, .02), (1.20, .05, .06), 'brass') for y in (1.16, 2.90)]
        for r in range(4):
            for c in range(4):
                x, y = q * 2.10 - .42 + .28 * c, 2.66 - .42 * r; s.tube([(x, y, 0), (x, y, .08)], .014, 'iron', n=4)
                if (r * 5 + c * 3 + (q > 0)) % 4:
                    s.ringtube((x, y - .07, .07), .045, .012, 'gold', n=8, k=3); s.box((x, y - .20, .07), (.022, .18, .014), 'gold'); s.box((x + .025, y - .26, .07), (.05, .035, .012), 'gold')
        s.tube([(q * 2.86, 0, .05), (q * 2.86, 3.5, .05)], .10, 'copper', n=7); s.tube([(q * 2.86, 3.45, .05), (q * 2.86, 3.55, .05)], .16, 'brass', n=8); s.blob((q * 2.86, 3.76, .05), (.17, .22, .17), 'bulb', n=8, k=5)
    # its head: a dome, a cog in it, a key as long as your arm in neon
    s.rings([[(x, 3.0 + y, z) for x, y in ((-2.2, 0), (-2.0, .52), (-1.3, .95), (-.4, 1.12), (.4, 1.12), (1.3, .95), (2.0, .52), (2.2, 0))] for z in (-.50, -.08)], 'brass', crease=20); gear(s, (-1.35, 3.40, .02), .36, .08, 'copper', 10, BACK, spokes=5); gear(s, (1.40, 3.36, .02), .30, .08, 'gold', 9, BACK)
    s.ringtube((-.62, 3.56, .04), .20, .035, 'neon2', n=12, k=4); s.tube([(-.42, 3.56, .04), (.72, 3.56, .04)], .035, 'neon2', n=4); [s.tube([(x, 3.56, .04), (x, 3.34, .04)], .035, 'neon2', n=4) for x in (.50, .70)]
    _at(s, (1.95, 1.02, .16), lambda: (s.lathe([(.10, 0), (.10, .03), (.08, .09), (.02, .11)], 'gold', n=9), s.blob((0, .13, 0), .02, 'iron', n=5, k=3)))
    s.box((-1.95, 1.05, .14), (.34, .05, .24), 'hide'); s.box((-1.95, 1.08, .14), (.30, .03, .20), 'cream'); s.tube([(-1.70, 1.03, .18), (-1.52, 1.10, .10)], .012, 'enam2', n=4)
    [s.box((x, .52, .02), (.98, .60, .05), 'enam2') for x in (-2.2, -1.1, 0, 1.1, 2.2)]; bolts(s, [(x + a * .42, .52 + b * .24, .05) for x in (-2.2, -1.1, 0, 1.1, 2.2) for a in (-1, 1) for b in (-1, 1)], .028)


@prop(F, 64)
def SetEngine(s):
    """A cabinet with a face to talk to: its screen's place is 1.52 x 1.17, the middle 1.62 up, at z .20. Paint, Glow, Neon."""
    mats(s, 99); s.box((0, .46, 0), (1.5, .92, .42), 'enam', bevel=.05); s.box((0, .08, 0), (1.62, .16, .56), 'iron'); s.box((0, 1.62, -.02), (1.86, 1.52, .40), 'enam', bevel=.08); s.box((0, 1.62, .185), (1.62, 1.27, .03), 'night'); [s.tube([(q * .97, 1.0, .02), (q * .97, 2.24, .02)], .05, 'brass', n=6) for q in (-1, 1)]; [s.tube([(-.55 + .22 * k, .74, .21), (-.55 + .22 * k, .74, .27)], .05, ('neon', 'bulb', 'enam2', 'bulb', 'neon2', 'enam2')[k], n=8) for k in range(6)]; s.box((0, .42, .22), (.9, .28, .03), 'brass'); [s.box((0, .33 + .06 * k, .24), (.8, .02, .02), 'night') for k in range(4)]
    s.tube([(-.4, 2.36, 0), (-.7, 3.0, 0)], .014, 'steel', n=4); s.tube([(.4, 2.36, 0), (.6, 2.9, 0)], .014, 'steel', n=4); s.blob((-.7, 3.02, 0), .06, 'neon2', n=6, k=4); s.blob((.6, 2.92, 0), .06, 'neon', n=6, k=4)


@prop(F, 64, ground=None)
def WayPole(s):
    """A signpost of pipe, 5.4 high, with six boards to write on, 2.3 x .42 each: at heights 4.5, 4.0, 3.5, 3.0, 2.5, 2.0, sticking out by turns to +x and -x, words on both faces (z +-.08). Paint, Fabric, Glow."""
    mats(s, 99); s.lathe([(.42, 0), (.44, .10), (.20, .20), (.16, .34)], 'iron', n=10); s.tube([(0, .2, 0), (0, 5.0, 0)], [.11, .08], 'copper', n=7)
    for k in range(6):
        y = 4.5 - .5 * k; q = 1 if k % 2 == 0 else -1; O = [(0, -.21), (2.05, -.21), (2.30, 0), (2.05, .21), (0, .21)]; s.slab([(q * (a + .06), b) for a, b in O][::q], .12, ('enam', 'enam2', 'cream')[k % 3], c=(0, y, 0)); s.belt((0, y, 0), .12, .12, .16, .03, 'brass', n=8); bolts(s, [(q * a, y, z) for a in (.22, 1.98) for z in (-.07, .07)], .03)
    gear(s, (0, 5.05, 0), .34, .10, 'gold', 10); s.blob((0, 5.52, 0), (.15, .19, .15), 'bulb', n=8, k=5); s.tube([(0, 5.3, 0), (0, 5.4, 0)], .10, 'brass', n=7)


@prop(F, 64, ground=None)
def TramCar(s):
    """The tram that brings people to Bigdig, 7.4 long (along x), its near side (+z) open so you can sit in it: 2.6 deep, its floor .42 up. Paint, Fabric, Glow, Glass."""
    mats(s, 99); L = 3.7; s.box((0, .32, 0), (2 * L, .20, 2.6), 'iron'); s.box((0, .43, 0), (2 * L - .1, .04, 2.5), 'plank')
    for x in (-2.4, 2.4):
        for z in (-1.05, 1.05):
            s.tube([(x, .28, z - .07), (x, .28, z + .07)], .32, 'steel', n=10); s.tube([(x, .28, z - .10), (x, .28, z + .10)], .12, 'brass', n=7)
    s.box((0, .98, -1.24), (2 * L, 1.05, .10), 'enam'); s.box((0, 1.56, -1.24), (2 * L + .04, .10, .14), 'brass'); s.box((0, 2.72, -1.24), (2 * L, .28, .10), 'enam2')
    for k in range(7):
        x = -L + .1 + (2 * L - .2) * k / 6; s.box((x, 2.1, -1.24), (.12, 1.1, .10), 'enam'); k < 6 and s.box((x + 1.2 * .5, 2.1, -1.26), (1.02, .94, .02), 'glass')
    for q in (-1, 1):                           # its ends
        s.box((q * L, .98, 0), (.10, 1.05, 2.5), 'enam'); s.box((q * L, 1.56, 0), (.14, .10, 2.56), 'brass'); [s.box((q * L, 2.15, z), (.10, 1.2, .12), 'enam') for z in (-1.2, 0, 1.2)]; s.box((q * L, 2.72, 0), (.10, .28, 2.5), 'enam2'); s.tube([(q * L, 1.0, 0), (q * (L + .16), 1.0, 0)], [.22, .26], 'brass', n=9); s.blob((q * (L + .17), 1.0, 0), (.06, .20, .20), 'bulb', n=9, k=4); s.box((q * (L + .10), .42, 0), (.18, .22, 2.3), 'iron')
    [s.tube([(x, .44, 1.18), (x, 2.7, 1.18)], .045, 'brass', n=6) for x in (-L + .1, -1.3, 1.3, L - .1)]; s.box((0, 2.80, 1.2), (2 * L, .22, .12), 'enam2')
    s.rings([[(x, 2.86 + .34 * math.cos(z / 1.5 * 1.3) - .10, z) for z in np.linspace(-1.42, 1.42, 7)] + [(x, 2.84, 1.42), (x, 2.84, -1.42)] for x in (-L - .15, L + .15)], 'cream', crease=40); s.box((0, 3.24, 0), (2 * L - 1.4, .22, .9), 'enam')
    s.tube([(-.6, 3.3, 0), (.9, 4.4, 0)], .04, 'iron', n=4); s.tube([(.9, 4.4, -.6), (.9, 4.4, .6)], .035, 'copper', n=5)
    for x in (-2.5, 0, 2.5):                    # slatted seats down the back
        s.box((x, .92, -.86), (1.9, .07, .56), 'plank'); s.box((x, 1.34, -1.10), (1.9, .55, .06), 'plank', rot=(-8, 0, 0)); s.box((x, .66, -.78), (1.7, .46, .08), 'iron')
    [s.tube([(x, 2.76, -.2), (x, 2.45, -.2)], .010, 'hide', n=3) or s.ringtube((x, 2.38, -.2), .07, .012, 'cream', n=8, k=3) for x in (-2.8, -1.6, -.4, .8, 2.0, 3.0)]; [s.blob((x, 2.72, .3), (.10, .10, .10), 'bulb', n=7, k=4) for x in (-2, 0, 2)]


@prop(F, 64, ground=None)
def DeepBell(s):
    """The Deep Bell, as big as a hut, in a frame of girders over nothing much; it's cracked, and the crack glows. 5 across, 6.6 high; its mouth 1.5 up. Paint, Glow."""
    mats(s, 99)
    for q in (-1, 1):
        lattice(s, (q * 2.4, 0, 0), (q * 1.9, 6.0, 0), 1.0, .6, 5, r=.10, rb=.05); s.box((q * 2.4, .12, 0), (1.5, .24, 1.5), 'iron', bevel=.05); bolts(s, [(q * 2.4 + a * .58, .26, b * .58) for a in (-1, 1) for b in (-1, 1)], .08)
    s.box((0, 6.05, 0), (5.0, .50, .60), 'enam', bevel=.05); [gear(s, (q * 1.9, 6.05, .42), .50, .16, 'copper', 11, BACK, spokes=5) for q in (-1, 1)]; s.tube([(0, 5.8, 0), (0, 5.2, 0)], .16, 'iron', n=6); s.ringtube((0, 5.15, 0), .30, .11, 'iron', n=10, k=4)
    s.lathe([(1.70, 1.5), (1.74, 1.62), (1.50, 1.9), (1.22, 2.7), (1.08, 3.6), (.98, 4.3), (.70, 4.75), (.26, 4.95), (.26, 5.05)], 'gold', n=18, cap0=False); dish(s, [(1.66, 1.5), (1.42, 1.9), (1.10, 2.8), (.95, 3.9), (.60, 4.5)], 'copper', 18); [s.belt((0, y, 0), r, r, .10, .04, 'brass', n=18) for y, r in ((2.05, 1.44), (4.2, .99))]
    s.tube([(0, 4.4, 0), (0, 1.9, .10)], .06, 'iron', n=5); s.blob((0, 1.60, .10), (.34, .38, .34), 'iron', n=9, k=5); P = bend([(.30, 1.55, 1.70), (.12, 2.1, 1.42), (.34, 2.6, 1.22), (.16, 3.1, 1.13), (.26, 3.5, 1.07)], 8); s.tube(P, [(0, .09), (.6, .05), (1, .01)], 'molten', n=4)


# ------------------------------------------------------------------ to play with, to drink from
@prop(F, 64, n=4)
def Arcade(s, i):
    """A machine that wants your coppers, 1 across and 2.1 high: 0 Claw & Order (a crane over a heap of prizes), 1 Rust Bucket (a screen and two sticks), 2 Lucky Lode (three drums and a lever), 3 Strong as an Ox (a pad to hit and a bell). Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 99)
    if i == 0:
        s.box((0, .42, 0), (1.1, .84, 1.0), 'enam', bevel=.04); s.box((0, .88, 0), (1.18, .08, 1.08), 'brass'); s.box((0, 2.08, 0), (1.18, .26, 1.08), 'enam2', bevel=.03); [s.box((q * .53, 1.45, p * .48), (.07, 1.06, .07), 'brass') for q in (-1, 1) for p in (-1, 1)]; s.box((0, 1.45, -.49), (1.0, 1.06, .02), 'night'); r = np.random.default_rng(2)
        [s.blob((r.uniform(-.42, .42), .98 + r.uniform(0, .16), r.uniform(-.36, .36)), r.uniform(.09, .14), ('enam', 'enam2', 'neon', 'gold', 'verdi', 'skyb')[k % 6], n=6, k=4) for k in range(16)]; s.tube([(-.5, 1.88, .05), (.5, 1.88, .05)], .025, 'steel', n=4); s.tube([(.12, 1.88, .05), (.12, 1.55, .05)], .014, 'steel', n=3); s.blob((.12, 1.52, .05), .06, 'brass', n=6, k=4); [s.tube(bend([(.12, 1.50, .05), (.12 + .11 * math.sin(a), 1.42, .05 + .11 * math.cos(a)), (.12 + .05 * math.sin(a), 1.30, .05 + .05 * math.cos(a))], 3), .012, 'steel', n=3) for a in (0, 2.1, 4.2)]
        s.box((-.25, .72, .52), (.34, .16, .06), 'night'); s.tube([(.24, .92, .46), (.26, 1.08, .50)], .016, 'steel', n=4); s.blob((.26, 1.10, .50), .04, 'neon2', n=6, k=4); [s.blob((-.44 + .22 * k, 2.08, .56), .045, 'bulb', n=5, k=3) for k in range(5)]
    elif i == 1:
        s.rings([[(x, y, z) for z, y in ((-.45, 0), (.38, 0), (.38, .86), (.50, 1.0), (.18, 1.12), (.02, 1.72), (.30, 1.88), (.30, 2.14), (-.45, 2.14))] for x in (-.46, .46)], 'enam', crease=20); [s.rings([[(x + e, 1.02 + (y - 1.02) * 1.02, z * 1.04 - .0) for z, y in ((-.45, 0), (.38, 0), (.38, .86), (.50, 1.0), (.18, 1.12), (.02, 1.72), (.30, 1.88), (.30, 2.14), (-.45, 2.14))] for e in (-.03, .03)], 'enam2', crease=20) for x in (-.47, .47)]
        s.box((0, 1.42, .115), (.74, .52, .02), 'night', rot=(-15, 0, 0)); [s.box((-.24 + .16 * k, 1.36 + .06 * (k % 3), .145 - .015 * (k % 3)), (.09, .06, .012), ('neon', 'neon2', 'bulb', 'neon')[k], rot=(-15, 0, 0)) for k in range(4)]; s.box((0, 1.22, .175), (.30, .04, .012), 'bulb', rot=(-15, 0, 0)); s.box((0, 2.01, .31), (.80, .18, .02), 'bulb')
        for x in (-.24, .24):
            s.tube([(x, 1.02, .38), (x, 1.14, .36)], .012, 'steel', n=4); s.blob((x, 1.16, .36), .035, ('neon', 'neon2')[x > 0], n=6, k=4); [s.tube([(x + .10 + .06 * k, 1.03, .36), (x + .10 + .06 * k, 1.055, .355)], .022, ('bulb', 'neon2')[k], n=6) for k in range(2)]
        s.box((0, .44, .395), (.24, .34, .02), 'brass'); [s.box((q * .05, .52, .41), (.03, .07, .01), 'neon') for q in (-1, 1)]
    elif i == 2:
        s.box((0, .44, 0), (.94, .88, .66), 'enam', bevel=.04); s.rings([[(x, y, z) for z, y in ((-.33, .88), (.33, .88), (.33, 1.02), (.16, 1.14), (.16, 1.62), (.06, 1.90), (-.33, 1.94))] for x in (-.46, .46)], 'enam', crease=25); s.box((0, 1.38, .165), (.76, .36, .02), 'brass'); s.box((0, 1.38, .175), (.68, .27, .02), 'cream'); [s.box((-.11 + .22 * k - .11 * 0 - .0, 1.38, .19), (.012, .27, .012), 'night') for k in range(2)]
        for k in range(3):
            x = -.22 + .22 * k; gear(s, (x, 1.38, .20), .075, .02, 'gold', 7, BACK) if k != 1 else s.gem((x, 1.36, .20), .06, .17, 'neon2', n=6)
        s.tube([(.47, 1.20, 0), (.56, 1.20, 0), (.60, 1.66, .06)], .022, 'steel', n=5); s.blob((.60, 1.70, .06), .06, 'neon2', n=7, k=4); s.box((0, .98, .36), (.60, .06, .14), 'brass'); [s.tube([(-.12 + .08 * k, 1.01, .36), (-.12 + .08 * k, 1.035, .36)], .04, 'gold', n=7) for k in range(4)]
        [s.blob((.42 * math.cos(a), 1.94 + .34 * math.sin(a), -.10), .05, 'bulb', n=5, k=3) for a in np.linspace(0, math.pi, 7)]; s.slab([(.40 * math.cos(a), .32 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .16, 'enam2', c=(0, 1.93, -.16)); s.box((0, .46, .34), (.62, .50, .02), 'enam2')
    else:
        s.box((0, .20, .2), (.9, .40, .9), 'enam', bevel=.04); s.tube([(0, .40, .3), (0, .52, .3)], .26, 'rubber', n=12); s.box((0, 1.6, -.30), (.62, 2.8, .16), 'enam2'); s.box((0, 1.7, -.20), (.20, 2.2, .03), 'night'); [s.box((0, .80 + .28 * k, -.18), (.16, .10, .02), ('neon', 'neon', 'bulb', 'bulb', 'bulb', 'neon2', 'neon2')[k]) for k in range(7)]
        _at(s, (0, 3.02, -.22), lambda: (s.lathe([(.20, 0), (.18, .06), (.12, .22), (.02, .28)], 'gold', n=10), s.blob((0, .0, 0), .05, 'iron', n=6, k=4))); s.tube([(.62, 0, .5), (.60, .95, .38)], .035, 'plank', n=6); s.tube([(.44, .98, .38), (.78, .98, .38)], .12, 'walnut', n=9); s.belt((.61, .98, .38), .125, .125, .05, .012, 'iron', n=9, tilt=(0, 0, 90))


@prop(F, 64)
def Jukebox(s):
    """Horns, valves and a drum of records under glass; it knows what you'd like better than you do. 1.3 across, 2.3 high. Paint, Glow, Neon, Neon2."""
    mats(s, 99); s.box((0, .44, 0), (1.24, .88, .66), 'enam', bevel=.06); s.rings([[(x, y, z) for x, y in [(-.60, .88), (.60, .88)] + [(.60 * math.cos(a), 1.34 + .60 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]] for z in (-.30, .30)], 'enam', crease=30)
    for r, m in ((.56, 'neon2'), (.47, 'bulb'), (.38, 'neon')):
        s.tube([(-r, .92, .32), (-r, 1.34, .32)] + [(r * math.cos(a), 1.34 + r * math.sin(a), .32) for a in np.linspace(math.pi, 0, 11)] + [(r, .92, .32)], .034, m, n=5)
    s.box((0, 1.18, .30), (.58, .50, .02), 'night'); [s.tube([(-.20 + .08 * k, 1.20, .30), (-.20 + .08 * k + .012, 1.20, .33)], .15, ('night', 'iron')[k % 2], n=10) for k in range(5)]; s.tube([(.06, 1.42, .33), (.10, 1.24, .35)], .012, 'steel', n=4); s.box((0, .50, .34), (.90, .56, .03), 'brass'); [s.box((0, .32 + .09 * k, .36), (.82, .035, .02), 'night') for k in range(5)]
    for q in (-1, 1):
        horn(s, bend([(q * .50, 1.7, -.10), (q * .78, 2.0, -.05), (q * .86, 2.25, .22), (q * .80, 2.30, .46)], 6), [.04, .045, .06, .09, .14, .21, .30]); s.blob((q * .61, .92, .24), (.09, .12, .09), 'bulb', n=7, k=4)
    [s.tube([(-.24 + .12 * k, .84, .34), (-.24 + .12 * k, .84, .37)], .035, ('neon', 'bulb', 'neon2', 'bulb', 'neon')[k], n=7) for k in range(5)]


@prop(F, 64, n=3)
def Vendor(s, i):
    """0 a fizz machine, 1.1 across and 2.2 high, lit from inside; 1 a cart of popped corn with a wheel each side; 2 a booth a ticket-seller could just stand up in. Paint, Fabric, Glow, Neon, Neon2, Glass."""
    mats(s, 99)
    if i == 0:
        s.box((0, 1.08, 0), (1.1, 2.16, .74), 'enam', bevel=.10); s.box((-.12, 1.30, .37), (.70, 1.30, .02), 'glass')
        for y in (.82, 1.16, 1.50):
            s.box((-.12, y - .02, .40), (.70, .03, .06), 'steel'); [bottle(s, (-.36 + .16 * k, y, .41), .24, .045, ('neon', 'bulb', 'neon2', 'neon')[(k + int(y * 3)) % 4]) for k in range(4)]
        s.box((.38, 1.30, .38), (.20, 1.0, .03), 'enam2'); [s.tube([(.38, 1.62 - .14 * k, .39), (.38, 1.62 - .14 * k, .42)], .04, ('neon', 'bulb', 'neon2')[k], n=7) for k in range(3)]; s.box((.38, 1.08, .40), (.10, .03, .02), 'night'); s.box((-.05, .42, .38), (.70, .26, .03), 'night'); s.box((0, 2.06, .38), (.92, .16, .02), 'bulb')
        s.tube(bend([(.3, 2.16, -.1), (.3, 2.5, -.1), (.5, 2.6, -.1), (.66, 2.4, -.1), (.66, 1.6, -.1)], 7), .045, 'copper', n=6)
    elif i == 1:
        s.box((0, .72, 0), (1.3, .36, .72), 'enam', bevel=.03); s.box((0, .92, 0), (1.38, .05, .80), 'brass'); [s.box((q * .60, 1.42, p * .33), (.05, 1.0, .05), 'brass') for q in (-1, 1) for p in (-1, 1)]; s.box((0, 1.94, 0), (1.40, .08, .82), 'enam2'); s.rings([[(x * k, 1.98 + h, z * k) for x, z in ((-.72, -.44), (.72, -.44), (.72, .44), (-.72, .44))] for k, h in ((1, 0), (.55, .22), (.10, .34))], 'cloth', crease=20)
        s.blob((0, 1.06, 0), (.52, .24, .28), 'cream', n=10, k=5, shape=lambda p: p * (1 + .10 * math.sin(p[0] * 23) * math.sin(p[2] * 19))); s.tube([(0, 1.9, 0), (0, 1.72, 0)], .03, 'iron', n=4); _at(s, (0, 1.44, 0), lambda: s.lathe([(.10, 0), (.20, .08), (.20, .24), (.05, .32)], 'copper', n=9)); [s.blob((-.52 + .26 * k, 1.94, .42), .045, 'bulb', n=5, k=3) for k in range(5)]
        for q in (-1, 1):
            gear(s, (q * .72, .44, -.05), .44, .06, 'brass', 14, rot=(0, 90, 0), spokes=6)
        s.tube([(-.9, .82, .0), (-1.25, .86, .0)], .03, 'plank', n=5); s.box((0, .28, .2), (.08, .56, .08), 'iron')
    else:
        P = [(math.sin(TAU * (k + .5) / 6) * .82, math.cos(TAU * (k + .5) / 6) * .82) for k in range(6)]; s.rings([[(x, y, z) for x, z in P] for y in (0, 1.02)], 'enam', cap0=False, crease=20); s.rings([[(x * 1.06, y, z * 1.06) for x, z in P] for y in (1.0, 1.08)], 'brass', crease=20); [s.tube([(x * .97, 1.05, z * .97), (x * .97, 2.3, z * .97)], .045, 'brass', n=5) for x, z in P]; s.rings([[(x * k, y, z * k) for x, z in P] for y, k in ((2.28, 1.12), (2.50, 1.16), (2.56, 1.0), (3.10, .10))], ['enam2', 'enam2', 'enam'], crease=20); s.blob((0, 3.2, 0), .12, 'bulb', n=7, k=5)
        [s.blob((x * 1.17 * .5 + x2 * 1.17 * .5, 2.39, z * 1.17 * .5 + z2 * 1.17 * .5), .05, 'bulb', n=5, k=3) for (x, z), (x2, z2) in zip(P, P[1:] + P[:1])]; s.box((0, 1.13, .70), (.50, .06, .22), 'plank'); s.box((0, 2.12, .74), (.86, .22, .04), 'night'); s.tube([(-.16, 1.16, .66), (.16, 1.16, .66)], .06, 'cream', n=8)


@prop(F, 64, ground=None)
def Oracle(s):
    """Madame Gearhart: a clockwork goblin in a glass case who's never wrong because she never says when. 1.2 across, 2.7 high. Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 99); s.box((0, .46, 0), (1.2, .92, .96), 'enam', bevel=.05); s.box((0, .95, 0), (1.28, .07, 1.04), 'brass'); [s.box((q * .57, 1.60, p * .45), (.07, 1.28, .07), 'brass') for q in (-1, 1) for p in (-1, 1)]; s.box((0, 1.6, -.46), (1.1, 1.28, .03), 'enam2'); s.box((0, 2.28, 0), (1.30, .14, 1.06), 'brass'); s.rings([[(x * k, 2.35 + h, z * k) for x, z in ((-.64, -.52), (.64, -.52), (.64, .52), (-.64, .52))] for k, h in ((1, 0), (.72, .26), (.15, .50))], 'enam', crease=20); s.blob((0, 2.96, 0), .11, 'neon2', n=7, k=5)
    _at(s, (0, .98, -.10), lambda: s.lathe([(.40, 0), (.36, .20), (.20, .48), (.10, .56)], 'cloth', n=9)); s.blob((0, 1.68, -.08), (.18, .20, .18), 'verdi', n=10, k=7); s.spike((0, 1.66, .08), (0, 1.60, .26), .045, 'verdi', n=5, steps=1); [s.slab([(0, -.06), (.26, .10), (.06, .10)], .025, 'verdi', c=(q * .15, 1.70, -.08), rot=(0, 0 if q > 0 else 180, 0)) for q in (-1, 1)]; [s.blob((q * .07, 1.73, .08), .035, 'neon', n=6, k=4) for q in (-1, 1)]; s.box((0, 1.56, .08), (.12, .03, .03), 'night')
    s.belt((0, 1.84, -.08), .19, .19, .10, .03, 'cloth', n=10); s.gem((0, 1.92, .10), .05, .13, 'neon2', n=6); [s.tube(bend([(q * .22, 1.40, -.06), (q * .38, 1.22, .10), (q * .20, 1.14, .24)], 4), .045, 'cloth', n=5) for q in (-1, 1)]; [s.blob((q * .18, 1.14, .26), (.05, .04, .06), 'verdi', n=6, k=3) for q in (-1, 1)]; s.blob((0, 1.14, .28), (.13, .13, .13), 'neon', n=10, k=6); s.tube([(0, .98, .28), (0, 1.03, .28)], [.12, .08], 'brass', n=8)
    s.box((0, .52, .49), (.70, .44, .02), 'brass'); s.box((0, .60, .51), (.44, .06, .02), 'night'); s.sheet(lambda u, v: vec((u - .5) * .20, .60 - .16 * v, .52 + .05 * v), 1, 3, .01, 'cream'); s.box((.24, .42, .51), (.05, .09, .02), 'night')


@prop(F, 64, ground=None)
def BonkBox(s):
    """The box for Bonk: nine holes in a sloping top, 1.7 across, .95 up at the front, with a board behind it. (Who pops up out of the holes, and the score, are the game's.) Paint, Fabric, Glow, Neon."""
    mats(s, 99); y0, y1 = .86, 1.10; s.rings([[(x, y, z) for z, y in ((-.62, 0), (.62, 0), (.62, y0), (-.62, y1))] for x in (-.88, .88)], 'enam', crease=20); a = -math.degrees(math.atan2(y1 - y0, 1.24)) * -1
    for r in range(3):
        for c in range(3):
            x, z = -.54 + .54 * c, .40 - .40 * r; y = y0 + (y1 - y0) * (.62 - z) / 1.24; s.ringtube((x, y + .012, z), .165, .030, 'brass', n=12, k=4, rot=(90 + a, 0, 0)); s.tube([(x, y - .02, z), (x, y + .008, z + .0)], .150, 'night', n=12)
    s.box((0, .46, .63), (1.4, .50, .02), 'enam2'); [s.blob((-.66 + .22 * k, .84, .66), .035, 'bulb', n=5, k=3) for k in range(7)]; s.box((0, 1.78, -.68), (1.86, 1.36, .12), 'enam', bevel=.04); s.box((0, 1.86, -.61), (1.62, 1.00, .02), 'night'); [s.blob((x, 2.52, -.62), .055, 'bulb', n=5, k=3) for x in np.linspace(-.8, .8, 7)]; [s.tube([(q * .92, 0, -.68), (q * .92, 2.5, -.68)], .05, 'brass', n=5) for q in (-1, 1)]


@prop(F, 64, n=2, ground=None)
def Bonkee(s, i):
    """Who lives in the holes: 0 a tin mole with a lamp on his hat, 1 a round thing with a fuse (don't). His feet at y 0, .36 high. Paint, Glow, Neon2."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.11, -.12), (.125, .05), (.12, .20), (.07, .29), (.01, .32)], 'rust', n=9); s.blob((0, .16, .115), (.05, .035, .04), 'enam', n=6, k=4); [s.blob((q * .05, .22, .10), .020, 'bulb', n=5, k=3) for q in (-1, 1)]; s.lathe([(.135, .235), (.12, .27), (.07, .34), (.01, .36)], 'brass', n=9); s.tube([(0, .29, .09), (0, .29, .13)], .035, 'brass', n=7); s.blob((0, .29, .135), (.025, .025, .01), 'bulb', n=6, k=3); [s.box((q * .02, .115, .125), (.025, .035, .01), 'cream') for q in (-1, 1)]; [s.blob((q * .13, .08, .05), (.045, .03, .05), 'steel', n=6, k=3) for q in (-1, 1)]
    else:
        s.blob((0, .13, 0), (.13, .13, .13), 'iron', n=10, k=6); s.tube([(0, .24, 0), (0, .28, 0)], .04, 'brass', n=7); s.tube(bend([(0, .28, 0), (.03, .34, 0), (.08, .35, .02)], 3), .012, 'rope', n=4); s.blob((.085, .355, .02), .028, 'neon2', n=5, k=3); [s.blob((q * .045, .16, .115), .022, 'cream', n=5, k=3) for q in (-1, 1)]; [s.box((q * .045, .20, .12), (.05, .012, .01), 'cream', rot=(0, 0, q * 24)) for q in (-1, 1)]


# ------------------------------------------------------------------ the music
@prop(F, 64)
def Decks(s):
    """Where the music's made on the neon deck: two turntables on a tram's nose, valves, a horn at each end. 3.2 across, 1.15 high; you stand at -z and face +z. Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 99); s.rings([[(x, y, z) for x, z in ((-1.6, -.45), (1.6, -.45), (1.6, .10), (1.2, .52), (-1.2, .52), (-1.6, .10))] for y in (0, .95)], 'enam', crease=25); s.rings([[(x * k, y, z * k) for x, z in ((-1.6, -.45), (1.6, -.45), (1.6, .10), (1.2, .52), (-1.2, .52), (-1.6, .10))] for y, k in ((.93, 1.05), (1.03, 1.05))], 'brass', crease=25)
    for x in (-.85, .85):
        s.tube([(x, 1.03, -.05), (x, 1.07, -.05)], .30, 'steel', n=16); s.tube([(x, 1.07, -.05), (x, 1.09, -.05)], .27, 'night', n=16); s.tube([(x, 1.09, -.05), (x, 1.10, -.05)], .09, ('neon', 'neon2')[x > 0], n=9); s.tube([(x + .36, 1.10, -.28), (x + .34, 1.14, .02), (x + .18, 1.11, .08)], .012, 'steel', n=4)
    [s.box((-.24 + .12 * k, 1.06, .02), (.03, .04, .30), 'night') for k in range(5)]; [s.box((-.24 + .12 * k, 1.09, -.06 + .05 * ((k * 3) % 5)), (.06, .05, .04), 'cream') for k in range(5)]; [s.tube([(-.20 + .20 * k, 1.03, .26), (-.20 + .20 * k, 1.20, .26)], .045, ('neon', 'bulb', 'neon2')[k], n=6) for k in range(3)]
    with front(s, .52):
        gear(s, (0, .48, -.03), .38, .08, 'gold', 12, spokes=6); [s.tube([(q * .55, .20 + .14 * k, -.02), (q * 1.02, .20 + .14 * k, -.02)], .024, ('neon', 'neon2')[k % 2], n=4) for q in (-1, 1) for k in range(5)]


@prop(F, 64, n=2)
def Speaker(s, i):
    """0 a stack of them, 1.3 across and 2.9 high, each hung on the one below a little crooked, two horns for ears on the top one and a grin; 1 one by itself, 1 high. Paint, Fabric, Neon."""
    mats(s, 99); O = lambda w, h, c, z: [(-w + c, h[0], z), (w - c, h[0], z), (w, h[0] + c, z), (w * 1.04, h[1] - c, z), (w * 1.04 - c, h[1], z), (-w * 1.04 + c, h[1], z), (-w * 1.04, h[1] - c, z), (-w, h[0] + c, z)]
    for k, (y, h, a) in enumerate(((0, 1.0, 0), (1.0, 1.0, 4), (2.0, .9, -5)) if i == 0 else ((0, 1.0, 0),)):
        w = .64 - .05 * k; d = .42 - .03 * k
        with s.at((0, y, 0), (0, a, (0, 1.5, -2.5)[k])):
            H = lambda q: (.02 + (h - .04) * (1 - q) / 2, h - .02 - (h - .04) * (1 - q) / 2); s.rings([O(w * q, H(q2), .13, z) for z, q, q2 in ((-d, .62, .74), (-d * .5, .84, .92), (d * .72, 1.0, 1.0), (d, .98, .985), (d, .86, .88), (d * .84, .84, .86))], ['enam', 'enam', 'enam', 'brass', 'night'], cap1='night', crease=26); z = d * .84
            if k < 2:
                s.ringtube((0, h * .5, z + .05), .36, .045, 'brass', n=16, k=4); s.tube([(0, h * .5, z + .07), (0, h * .5, z - .02)], [.34, .12], 'rubber', n=14); s.blob((0, h * .5, z + .02), (.13, .13, .08), 'steel', n=9, k=4); s.ringtube((0, h * .5, z + .07), .26, .014, 'neon', n=14, k=3)
            else:
                M = [(-.34, .26), (-.16, .18), (.16, .18), (.34, .26), (.30, .36), (-.30, .36)]; s.slab(M, .05, 'neon', c=(0, 0, z + .01)); [s.spike((x, .37, z + .05), (x, .24 + .03 * (j % 2), z + .06), .045, 'cream', n=4, steps=1) for j, x in enumerate(np.linspace(-.24, .24, 5))]; [(s.ringtube((q * .20, .62, z + .03), .135, .03, 'brass', n=10, k=3), s.blob((q * .20, .62, z + .02), (.10, .10, .07), 'neon', n=8, k=4), s.blob((q * .20 + .02, .61, z + .08), (.035, .045, .03), 'rubber', n=6, k=3)) for q in (-1, 1)]
                for q in (-1, 1): s.tube(bend([(q * .34, h - .12, 0), (q * .50, h + .16, .0), (q * .70, h + .26, .08), (q * .90, h + .44, .20)], 6), [.05, .06, .075, .10, .15, .22, .32], 'copper', n=9, cap1='night', crease=40)
            bolts(s, [(b * w * .90, e, d + .005) for b in (-1, 1) for e in (.20, h - .20)], .032)
        i == 0 and k < 2 and [s.tube([(q * w * 1.02, y + h - .10, .1), (q * w * 1.08, y + h + .0, .12), (q * w * .98, y + h + .12, .1)], .025, 'iron', n=4) for q in (-1, 1)]


@prop(F, 64, ground=None)
def MirrorBall(s):
    """A cog-toothed ball of bits of mirror, 1.6 across, its hook at y 0, 1.6 below. It turns. Glow, Neon, Neon2, Glass."""
    mats(s, 99); s.tube([(0, 0, 0), (0, -.85, 0)], .025, 'iron', n=4); s.lathe([(.12, -.92), (.16, -.86), (.06, -.78)], 'brass', n=8); n, k = 14, 9; R = [[(.80 * math.cos(a) * math.sin(TAU * j / n), -1.68 + .80 * math.sin(a), .80 * math.cos(a) * math.cos(TAU * j / n)) for j in range(n)] for i, a in enumerate(np.linspace(-1.45, 1.45, k))]
    M = {}
    for i in range(k - 1):
        for j in range(n):
            q = [R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]]; m = ('steel', 'glass', 'tin', 'steel', 'neon', 'glass', 'steel', 'tin', 'neon2')[(i * 5 + j * 4) % 9]; v, f = M.setdefault(m, ([], [])); f.append(tuple(len(v) + e for e in range(4))); v.extend(q)
    for m, (v, f) in M.items():
        V = np.array(v); s.mesh(V, [q if np.dot(np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]), V[q[0]] - [0, -1.68, 0]) > 0 else q[::-1] for q in f], m, orient=False, crease=5)
    s.ringtube((0, -1.68, 0), .82, .05, 'brass', n=20, k=4, rot=(90, 0, 0))


@prop(F, 64, ground=None)
def NeonRibs(s):
    """What's over the dance floor: seven ribs of girder from the cog's edge (r 17.6) leaning in to a hoop 12 up, tubes of neon down each and round them, middle of the floor at the origin. Paint, Glow, Neon, Neon2."""
    mats(s, 99); n = 8; G = lambda t: (17.6 * (1 - t) + 6.0 * t + 3.4 * math.sin(math.pi * t), .2 + 11.8 * t ** .8)
    for k in range(n):
        if k == 1:                                          # (the tunnel's there: none stands in front of it)
            continue
        a = TAU * (k + .5) / n; d = vec(math.sin(a), 0, math.cos(a)); P = [d * r + [0, y, 0] for r, y in (G(t) for t in np.linspace(0, 1, 8))]; s.tube(P, [(0, .34), (1, .16)], 'enam', n=5); q = vec(math.cos(a), 0, -math.sin(a)); [s.tube([p - d * .26 + q * e * .22 for p in P], .055, ('neon', 'neon2')[(k + (e > 0)) % 2], n=4) for e in (-1, 1)]; s.box(tuple(d * 17.6 + [0, .22, 0]), (1.3, .5, 1.1), 'iron', rot=(0, math.degrees(a), 0), bevel=.06)
        c = P[5] - d * .2; s.tube([c, c - [0, .5, 0] - d * .25], .06, 'iron', n=4); s.tube([c - [0, .42, 0] - d * .2, c - [0, .85, 0] - d * .5], [.14, .28], 'iron', n=8); s.tube([c - [0, .84, 0] - d * .49, c - [0, .90, 0] - d * .53], .25, ('neon', 'neon2', 'bulb')[k % 3], n=8)
    for t, r_, m in ((.42, .07, 'neon2'), (.72, .07, 'neon'), (1.0, .10, 'bulb')):
        r, y = G(t); s.ringtube((0, y, 0), r - .3, r_, m, n=32, k=4, rot=(90, 0, 0))
    r, y = G(1); s.ringtube((0, y + .2, 0), r, .20, 'brass', n=24, k=5, rot=(90, 0, 0)); [s.tube([(r * math.sin(b), y + .2, r * math.cos(b)), (-r * math.sin(b), y + .2, -r * math.cos(b))], .10, 'iron', n=4) for b in (.4, .4 + math.pi / 2)]


# ------------------------------------------------------------------ the trades
@prop(F, 64, n=3)
def Mannequin(s, i):
    """Pipes and springs that hold up what you might be wearing next: 0 a robe with a cog clasp, 1 a coat of straps and a tool belt, 2 a hat on a hat on a hat. Paint, Fabric, Glow."""
    mats(s, 99); s.lathe([(.26, 0), (.27, .05), (.08, .10)], 'iron', n=9); s.tube([(0, .08, 0), (0, 1.5, 0)], .035, 'copper', n=5)
    if i < 2:
        m = ('cloth', 'hide')[i]; s.lathe([(.40, .28), (.34, .60), (.22, 1.06), (.27, 1.36), (.20, 1.52), (.08, 1.58)], m, n=11, sz=.72, cap0=False); [s.tube(bend([(q * .22, 1.44, 0), (q * .40, 1.12, .04), (q * .36, .82, .10)], 4), [.10, .10, .11, .13, .15], m, n=7) for q in (-1, 1)]; s.belt((0, 1.06, 0), .235, .17, .09, .02, ('gold', 'enam')[i], n=11)
        s.tube([(0, 1.56, 0), (0, 1.70, 0)], .04, 'brass', n=6); s.blob((0, 1.82, 0), (.13, .15, .13), 'brass', n=8, k=6); [s.blob((q * .05, 1.84, .115), .026, 'bulb', n=5, k=3) for q in (-1, 1)]
        if i == 0:
            gear(s, (0, 1.40, .20), .085, .03, 'gold', 8, BACK); s.lathe([(.30, 1.93), (.29, 1.96), (.14, 1.99), (.10, 2.26), (.01, 2.44)], 'enam', n=9); s.tube([(0, 1.0, .175), (.0, .32, .29)], .02, 'gold', n=4)
        else:
            [s.tube([(q * .16, 1.48, .08), (-q * .14, 1.10, .17)], .022, 'enam', n=4) for q in (-1, 1)]; [s.box((x, .98, .17), (.09, .14, .06), 'walnut') for x in (-.13, .02, .16)]; s.lathe([(.18, 1.93), (.16, 2.0), (.10, 2.07), (.02, 2.09)], 'enam2', n=9); [s.tube([(q * .06, 2.0, .15), (q * .06, 2.0, .20)], .05, 'brass', n=7) for q in (-1, 1)]
    else:
        y = 1.42
        for k in range(4):
            r = .30 - .045 * k; m = ('enam', 'cloth', 'hide', 'verdi')[k]; _at(s, (.03 * (-1) ** k, y, 0), lambda: (s.lathe([(r, 0), (r, .025), (r * .52, .04), (r * .48, .22), (r * .30, .26)], m, n=10), s.belt((0, .08, 0), r * .53, r * .53, .05, .012, 'gold', n=10))); y += .24
        s.spike((.03, y - .02, 0), (.14, y + .26, .05), .05, 'neon2', n=5)


@prop(F, 64, n=2)
def Rail(s, i):
    """0 a rail of robes, 2 across; 1 a press for them, steam and all. Paint, Fabric, Glow."""
    mats(s, 99)
    if i == 0:
        [s.tube([(q * .95, 0, 0), (q * .95, 1.86, 0)], .035, 'copper', n=5) for q in (-1, 1)]; [s.tube([(q * .95, .04, -.28), (q * .95, .04, .28)], .035, 'copper', n=5) for q in (-1, 1)]; s.tube([(-1.0, 1.82, 0), (1.0, 1.82, 0)], .03, 'brass', n=5)
        for k in range(8):
            x = -.78 + .22 * k; m = ('cloth', 'enam', 'verdi', 'hide', 'skyb', 'cream', 'enam', 'clay')[k]; s.ringtube((x, 1.84, 0), .04, .010, 'iron', n=6, k=3, rot=(0, 90, 0)); s.sheet(lambda u, v: vec(x + .03 * math.sin(v * 7 + u * 6 + k), 1.74 - v * (1.0 + .12 * (k % 3)), (u - .5) * (.36 + .26 * v) * (1 if v > .05 else .5)), 4, 5, .07, m)
    else:
        s.box((0, .40, 0), (1.3, .80, .60), 'enam', bevel=.04); s.box((0, .86, 0), (1.5, .10, .50), 'cream', bevel=.03); s.box((0, 1.04, -.02), (1.4, .10, .46), 'steel', bevel=.03, rot=(-12, 0, 0)); s.tube([(.5, 1.05, .22), (.62, 1.18, .46)], .03, 'walnut', n=5); s.tube(bend([(-.5, 1.0, -.2), (-.6, 1.5, -.3), (-.3, 1.8, -.3), (0, 1.2, -.25)], 7), .035, 'rubber', n=5)
        with front(s, .30):
            gauge(s, .35, .52, .13, 0, 30); wheel(s, (-.30, .50, 0), .13)


@prop(F, 64, n=2)
def WandRack(s, i):
    """0 a wall of tubes with a wand in each, 2.4 across and 2.4 high, its back at z 0; 1 a coil that spits when a wand's nearly ready, 2.3 high. Paint, Glow, Neon, Neon2."""
    mats(s, 99); r = np.random.default_rng(7 + i)
    if i == 0:
        s.box((0, 1.24, .10), (2.4, 2.4, .10), 'walnut', bevel=.02); [s.box((0, y, .12), (2.5, .10, .22), 'brass') for y in (.08, 2.44)]
        for a in range(4):
            y = .38 + .53 * a; s.box((0, y - .06, .19), (2.24, .05, .12), 'plank')
            for k in range(13):
                x = -1.05 + .175 * k; s.tube([(x, y - .04, .20), (x, y + .10, .20)], .050, 'glass', n=6); h = r.uniform(.24, .34); s.tube([(x, y - .02, .20), (x + r.uniform(-.02, .02), y + h, .20 + r.uniform(-.01, .02))], [.018, .009], ('walnuty', 'cream', 'copper', 'plank')[int(r.integers(4))], n=4); s.blob((x, y + h + .02, .205), .026, ('neon', 'bulb', 'neon2')[int(r.integers(3))], n=5, k=3)
    else:
        s.lathe([(.55, 0), (.58, .10), (.40, .22), (.34, .30)], 'walnut', n=12); s.lathe([(.24, .30), (.26, .40), (.18, 1.5), (.20, 1.56)], 'copper', n=12); [s.belt((0, .42 + .11 * k, 0), .262 - .0075 * k, .262 - .0075 * k, .035, .010, 'brass', n=12) for k in range(10)]; s.ringtube((0, 1.72, 0), .42, .16, 'steel', n=16, k=6, rot=(90, 0, 0)); s.blob((0, 1.78, 0), (.22, .16, .22), 'steel', n=9, k=5)
        for k in range(5):
            a = TAU * k / 5 + .4; p = vec(.50 * math.sin(a), 1.80, .50 * math.cos(a)); P = [p]
            for j in range(4):
                p = p + vec(math.sin(a) * .15 + r.uniform(-.08, .08), r.uniform(-.12, .16), math.cos(a) * .15 + r.uniform(-.08, .08)); P.append(p)
            s.tube(P, [.022, .016, .014, .010, .004], ('neon', 'neon2')[k % 2], n=3)


@prop(F, 64, n=2)
def GemCase(s, i):
    """0 a strongbox's worth under glass, on legs, 1.4 x .7; 1 a tree of rings and chains, 1.5 high. Paint, Crystal, Glow, Fabric."""
    mats(s, 99)
    if i == 0:
        [s.tube([(q * .62, 0, p * .27), (q * .58, .74, p * .24)], .035, 'brass', n=5) for q in (-1, 1) for p in (-1, 1)]; s.box((0, .80, 0), (1.4, .16, .70), 'enam', bevel=.02); s.box((0, .885, 0), (1.26, .02, .56), 'cloth'); [s.box((q * .68, 1.02, p * .33), (.04, .28, .04), 'brass') for q in (-1, 1) for p in (-1, 1)]; [s.box((0, 1.17, p * .33), (1.40, .04, .04), 'brass') for p in (-1, 1)]; [s.box((q * .68, 1.17, 0), (.04, .04, .70), 'brass') for q in (-1, 1)]
        for k in range(8):
            x, z = -.48 + .32 * (k % 4), -.12 + .26 * (k // 4); s.gem((x, .98, z), .065, .19, 'crystal', n=6) if (k + k // 4) % 2 else (s.ringtube((x, .96, z), .055, .016, 'gold', n=10, k=3), s.gem((x, 1.03, z), .028, .06, 'crystal', n=5))
    else:
        s.lathe([(.24, 0), (.25, .05), (.07, .12)], 'walnut', n=9); s.tube([(0, .1, 0), (0, 1.4, 0)], [.04, .02], 'gold', n=5); s.gem((0, 1.48, 0), .06, .18, 'crystal', n=6)
        for k in range(9):
            a, y = k * 2.4, .52 + .10 * k; l = .34 - .022 * k; c, q = math.cos(a), math.sin(a); s.tube(bend([(0, y, 0), (c * l * .6, y + .06, q * l * .6), (c * l, y + .02, q * l)], 3), .012, 'gold', n=4); s.ringtube((c * l, y - .035, q * l), .035, .009, 'gold', n=8, k=3, rot=(0, math.degrees(a), 0)); k % 2 and s.tube(bend([(c * l, y, q * l), (c * l * .7, y - .18, q * l * .7), (c * l * .4, y + .02, q * l * .4)], 5), .008, 'steel', n=3); k % 3 == 0 and s.gem((c * l, y - .11, q * l), .024, .07, 'crystal', n=5)


@prop(F, 64, n=3)
def Vat(s, i):
    """Something brewing: 0 a copper kettle on a burner, 1.3 across; 1 three flasks on a stand, joined up; 2 a cask with a glass front and bubbles going up it, 1.9 high. Paint, Glow, Neon, Neon2."""
    mats(s, 99)
    if i == 0:
        [s.tube([(.50 * math.sin(a), 0, .50 * math.cos(a)), (.44 * math.sin(a), .42, .44 * math.cos(a))], .045, 'iron', n=4) for a in (.5, 2.6, 4.7)]; s.lathe([(.16, .05), (.20, .16), (.12, .26)], 'brass', n=8); s.blob((0, .30, 0), (.16, .10, .16), 'molten', n=7, k=4); s.lathe([(.30, .38), (.58, .52), (.66, .84), (.60, 1.08), (.64, 1.12), (.64, 1.16)], 'copper', n=14, cap1=False); s.tube([(0, 1.06, 0), (0, 1.09, 0)], .60, 'spirit', n=14); [s.blob((.30 * math.cos(k * 2.1), 1.11, .30 * math.sin(k * 2.1)), .07 + .02 * (k % 2), 'spirit', n=6, k=4) for k in range(5)]; s.tube([(.25, 1.0, .1), (.62, 1.75, .28)], .025, 'plank', n=5); [s.blob((.64 * math.sin(a), .92, .64 * math.cos(a)), .04, 'brass', n=5, k=3) for a in np.arange(8) * TAU / 8]
    elif i == 1:
        s.box((0, .80, 0), (1.6, .07, .50), 'plank'); [s.tube([(q * .72, 0, p * .18), (q * .72, .78, p * .18)], .035, 'iron', n=4) for q in (-1, 1) for p in (-1, 1)]
        for x, r, m in ((-.52, .19, 'neon2'), (0, .23, 'spirit'), (.52, .17, 'neon')):
            _at(s, (x, .90, 0), lambda: (s.lathe([(r * .5, 0), (r, r * .7), (r * .92, r * 1.3), (r * .28, r * 2.1), (r * .26, r * 2.9)], m, n=11), s.belt((0, r * 2.9, 0), r * .30, r * .30, .05, .01, 'brass', n=8)))
        s.tube(bend([(-.52, 1.46, 0), (-.50, 1.72, 0), (-.10, 1.74, 0), (0, 1.60, 0)], 6), .026, 'copper', n=5); s.tube(bend([(0, 1.58, 0), (.06, 1.90, 0), (.46, 1.86, 0), (.52, 1.42, 0)], 7), .026, 'copper', n=5)
    else:
        s.lathe([(.46, 0), (.52, .10), (.50, .26)], 'iron', n=12); s.lathe([(.46, .26), (.56, .70), (.56, 1.20), (.46, 1.62)], 'plank', n=14); [s.belt((0, y, 0), r, r, .07, .02, 'brass', n=14) for y, r in ((.40, .50), (.72, .56), (1.18, .56), (1.50, .50))]; s.box((0, .95, .52), (.36, .92, .14), 'spirit', bevel=.04); [s.blob((-.06 + .06 * (k % 3), .58 + .13 * k, .60), .030 + .008 * (k % 2), 'cream', n=5, k=3) for k in range(6)]; s.lathe([(.46, 1.62), (.30, 1.76), (.10, 1.82)], 'copper', n=12); s.tube(bend([(0, 1.8, 0), (0, 2.05, 0), (.3, 2.1, 0), (.62, 1.9, 0), (.62, 1.0, 0)], 7), .04, 'copper', n=6); s.tube([(0, .34, .50), (0, .34, .66)], .035, 'brass', n=5)
        with front(s, .0):
            gauge(s, -.30, 1.30, .11, -.48, 20)


# ------------------------------------------------------------------ the forge and the works
@prop(F, 64, ground=None)
def BlastFurnace(s):
    """The forge's furnace: a brick bottle ten metres high, hoops round it, its mouth open to +z, a runnel of gold down to a mould, bellows beside it. 6 across. @Brick, Trim; Paint, Glow."""
    mats(s, 6); n = 14; P = [(2.9, 0), (3.0, 1.2), (2.6, 3.6), (1.7, 6.0), (1.35, 8.6), (1.6, 9.4), (1.45, 10.0)]; A = [TAU * (k + .5) / n for k in range(n)]; R = [[(r * math.sin(a), y, r * math.cos(a)) for a in A] for r, y in P]
    s.rings(R, 'tbrick', cap0=False, cap1=False, crease=30); [s.belt((0, y, 0), r, r, .30, .09, 'iron', n=n) for y, r in ((1.2, 3.02), (3.6, 2.62), (6.0, 1.74), (9.2, 1.60))]; s.tube([(0, 9.7, 0), (0, 9.75, 0)], 1.4, 'molten', n=n); [bolts(s, [(r * math.sin(a), y, r * math.cos(a)) for a in A[::2]], .10, 'brass') for y, r in ((1.2, 3.14), (3.6, 2.74))]
    s.box((0, 1.35, 2.72), (2.5, 2.7, .80), 'tbrick'); s.rings([[(x, y, z) for x, y in [(-.95, .55), (.95, .55)] + [(.95 * math.cos(q), 1.45 + .70 * math.sin(q)) for q in np.linspace(0, math.pi, 7)]] for z in (3.10, 3.14)], 'molten', crease=20); s.tube([(-1.05, .5, 3.14), (-1.05, 1.45, 3.14)] + [(1.05 * math.cos(q), 1.45 + .80 * math.sin(q), 3.14) for q in np.linspace(math.pi, 0, 8)] + [(1.05, .5, 3.14)], .14, 'iron', n=5); s.box((0, 2.80, 2.72), (2.9, .30, 1.1), 'iron')
    s.rings([[(x, y, z) for x, y in ((-.34, h + .22), (-.22, h), (.22, h), (.34, h + .22), (.24, h + .22), (.14, h + .10), (-.14, h + .10), (-.24, h + .22))] for z, h in ((3.1, .42), (4.6, .18), (5.4, .06))], 'iron', crease=20); s.rings([[(x, h + .12, z) for x in (-.18, .18)] + [(x, h + .13, z) for x in (.18, -.18)] for z, h in ((3.1, .42), (4.6, .18), (5.4, .06))], 'molten', crease=20)
    s.box((0, .10, 6.1), (1.5, .20, 1.5), 'iron', bevel=.04); [s.box((x, .21, 6.1), (.36, .04, 1.1), 'molten') for x in (-.46, 0, .46)]
    with s.at((3.6, 0, 1.2), (0, -35, 0)):      # the bellows
        s.box((0, .55, 0), (.9, .10, 1.7), 'plank', bevel=.03); s.rings([[(x * k, y, z * k2) for x, z in ((-.42, -.8), (.42, -.8), (.42, .8), (-.42, .8))] for y, k, k2 in ((.60, 1, 1), (.78, .9, .94), (.96, 1, 1), (1.14, .9, .94), (1.32, 1, 1))], 'hide', crease=20); s.box((0, 1.38, 0), (.9, .10, 1.7), 'plank', bevel=.03); s.tube([(0, 1.42, .7), (0, 1.9, 1.5)], .05, 'plank', n=5); s.tube([(0, .7, -.8), (0, .8, -1.5)], [.16, .08], 'copper', n=7); [s.box((q * .36, .26, p * .6), (.12, .52, .12), 'walnut') for q in (-1, 1) for p in (-1, 1)]
    [s.tube([(-.22, y, -np.interp(y, [p[1] for p in P], [p[0] for p in P]) - .10), (.22, y, -np.interp(y, [p[1] for p in P], [p[0] for p in P]) - .10)], .035, 'iron', n=4) for y in np.arange(.6, 8.6, .5)]          # rungs up its back
    s.tube([(2.3 * math.sin(a), 4.6 + .3 * math.sin(a * 2), 2.3 * math.cos(a)) for a in np.linspace(.6, 5.6, 16)] + [(-1.8, 7.4, 2.4)], .16, 'copper', n=6)


@prop(F, 64, n=4)
def Smithing(s, i):
    """0 an anvil on a stump with a sword half made, 1 a ladle of gold on a swivel, 2 a stack of ingots, 3 a rack of moulds and tongs. Paint, Glow."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.36, 0), (.32, .10), (.30, .50)], 'walnuty', n=9); s.box((0, .58, 0), (.44, .16, .30), 'iron', bevel=.03); s.box((0, .72, 0), (.28, .14, .20), 'iron'); s.box((.02, .85, 0), (.70, .14, .26), 'steel', bevel=.02); s.spike((.36, .86, 0), (.66, .90, 0), .10, 'steel', n=6, steps=1); s.box((-.05, .935, .02), (.70, .025, .09), 'molten', rot=(0, 14, 0)); s.box((.38, .95, -.07), (.20, .03, .05), 'steel', rot=(0, 14, 0)); s.tube([(-.20, .98, -.02), (-.42, 1.02, .34)], .022, 'plank', n=5); s.box((-.18, .99, -.05), (.12, .10, .20), 'iron', rot=(0, 30, 0))
    elif i == 1:
        for q in (-1, 1):
            s.tube([(q * .62, 0, -.3), (q * .62, 1.2, 0), (q * .62, 0, .3)], .05, 'iron', n=5)
        s.tube([(-.72, 1.2, 0), (.72, 1.2, 0)], .05, 'steel', n=6)
        with s.at((0, 1.15, 0), (18, 0, 0)):
            s.lathe([(.26, -.60), (.40, -.50), (.46, .10), (.50, .14)], 'iron', n=12, cap1=False); s.tube([(0, .02, 0), (0, .06, 0)], .45, 'molten', n=12); s.box((0, .12, .48), (.24, .08, .18), 'iron')
        wheel(s, (.82, 1.2, .14), .30, 'enam', (0, -90, 0)); s.tube([(0, 1.08, .57), (0, .92, .63), (0, .30, .70), (0, .04, .72)], [.05, .045, .035, .06], 'molten', n=5); s.box((0, .06, .72), (.5, .12, .34), 'iron')
    elif i == 2:
        for k, (x, y, z, a) in enumerate([(-.42 + .42 * j, .09, 0, 0) for j in range(3)] + [(-.02, .27, -.24 + .24 * j, 90) for j in range(3)] + [(-.22 + .42 * j, .45, 0, 0) for j in range(2)] + [(0, .63, 0, 30)]):
            s.box((x, y, z), (.36, .16, .82 if a == 0 else .80), 'gold', rot=(0, a, 0), taper=(.76, .90))
        s.box((0, .0, 0), (1.5, .04, 1.0), 'plank')
    else:
        [s.tube([(q * .8, 0, 0), (q * .8, 1.8, 0)], .045, 'iron', n=5) for q in (-1, 1)]; [s.box((0, y, 0), (1.7, .06, .40), 'plank') for y in (.4, 1.0)]; [s.box((-.5 + .5 * k, .50, 0), (.38, .14, .30), 'clay', bevel=.02) for k in range(3)]; [s.box((-.45 + .45 * k, 1.09, 0), (.30, .12, .26), 'iron') for k in range(3)]; s.box((.45, 1.16, 0), (.18, .02, .14), 'molten'); s.tube([(-.8, 1.7, 0), (.8, 1.7, 0)], .03, 'iron', n=4)
        for k in range(4):
            x = -.55 + .36 * k; [s.tube(bend([(x, 1.70, .04), (x + q * .05, 1.45, .05), (x - q * .03, 1.25, .05), (x + q * .05, 1.13, .05)], 5), .014, 'steel', n=4) for q in (-1, 1)]


@prop(F, 64, n=4)
def Scrap(s, i):
    """What's always lying about: 0 a heap of cogs, 1 a stack of pipes, 2 springs and sheet in a crate, 3 a wheelbarrow of ore that hums. Paint, Glow, Crystal."""
    mats(s, 99); r = np.random.default_rng(i + 1)
    if i == 0:
        for k, (x, y, z, q, m, t) in enumerate(((0, .10, 0, .62, 'rust', (84, 0, 0)), (.42, .20, .16, .44, 'brass', (70, 30, 0)), (-.40, .24, .05, .46, 'copper', (62, -50, 0)), (.05, .34, -.16, .40, 'steel', (48, 160, 0)), (-.10, .50, .10, .32, 'brass', (66, 80, 0)), (.55, .10, -.42, .28, 'copper', (86, 0, 0)), (-.62, .08, .46, .26, 'gold', (86, 0, 0)))):
            gear(s, (x, y, z), q, .10, m, 9 + k % 4, t, spokes=5 if k % 3 == 0 else 0)
    elif i == 1:
        for k, (y, n) in enumerate(((.13, 5), (.36, 4), (.59, 3))):
            for j in range(n):
                z = (j - (n - 1) / 2) * .27; m = ('copper', 'verdi', 'brass', 'steel')[(j + k * 2) % 4]; l = 1.1 + .12 * ((j * 3 + k) % 3); s.tube([(-l, y, z), (l, y, z)], .125, m, n=8); s.tube([(l - .02, y, z), (l + .01, y, z)], .085, 'night', n=8); s.tube([(-l + .02, y, z), (-l - .01, y, z)], .085, 'night', n=8)
        [s.box((x, .30, q * .74), (.10, .60, .08), 'plank') for x in (-.8, .8) for q in (-1, 1)]
    elif i == 2:
        [s.box((0, y, q * .42), (1.1, .16, .06), 'plank') for y in (.12, .32, .52) for q in (-1, 1)]; [s.box((q * .54, y, 0), (.06, .16, .82), 'plank') for y in (.12, .32, .52) for q in (-1, 1)]; s.box((0, .20, 0), (1.0, .10, .8), 'night')
        for k in range(5):
            x, z, h = r.uniform(-.38, .38), r.uniform(-.28, .28), r.uniform(.5, .85); q = r.uniform(.06, .10); s.tube([(x + q * math.cos(j * .9), .2 + h * j / 30, z + q * math.sin(j * .9)) for j in range(31)], .016, ('steel', 'copper')[k % 2], n=3)
        [s.box((r.uniform(-.3, .3), .55 + .1 * k, r.uniform(-.2, .2)), (.5, .02, .4), ('tin', 'rust')[k % 2], rot=(r.uniform(-50, 50), r.uniform(0, 90), r.uniform(-30, 30))) for k in range(3)]
    else:
        s.rings([[(x * k, y, z * k - .05) for x, z in ((-.40, -.55), (.40, -.55), (.34, .55), (-.34, .55))] for y, k in ((.34, .72), (.72, 1.08))], 'enam', crease=20, cap1=False); s.blob((0, .72, -.05), (.38, .22, .50), 'rust', n=9, k=5, shape=lambda p: p * (1 + .12 * math.sin(p[0] * 17) * math.cos(p[2] * 15))); [s.gem((r.uniform(-.24, .24), .88, r.uniform(-.38, .28)), .05, .20, ('gold', 'crystal')[k % 2], n=5, rot=(r.uniform(-30, 30), 0, r.uniform(-30, 30))) for k in range(6)]; gear(s, (0, .24, .62), .24, .08, 'iron', 10, rot=(0, 90, 0), spokes=4); [s.tube([(q * .30, .46, -.5), (q * .28, .62, -1.1)], .03, 'plank', n=5) for q in (-1, 1)]; [s.tube([(q * .28, .40, -.40), (q * .30, .02, -.50)], .03, 'iron', n=4) for q in (-1, 1)]; [s.tube([(q * .26, .36, .3), (q * .07, .24, .62)], .025, 'iron', n=4) for q in (-1, 1)]


@prop(F, 64, n=3)
def Crate(s, i):
    """0 a crate with a cog on it, 1 two and a drum, 2 an open one packed with straw and something that glows. Paint, Glow, Neon."""
    mats(s, 99)
    if i == 0:
        goblin_crate(s, (0, 0, 0), .9, .8, 0, 0); gear(s, (0, .40, .52), .22, .03, 'enam', 9, BACK)
    elif i == 1:
        goblin_crate(s, (-.35, 0, 0), .8, .7, 8, 1); goblin_crate(s, (-.28, .74, 0), .6, .52, -14, 2); _at(s, (.48, 0, .12), lambda: (s.lathe([(.27, 0), (.29, .03), (.27, .06), (.27, .42), (.29, .45), (.27, .48), (.27, .82), (.29, .85), (.25, .86)], 'enam', n=11), s.tube([(.10, .86, 0), (.10, .90, 0)], .05, 'steel', n=6)))
    else:
        goblin_crate(s, (0, 0, 0), .92, .66, 4, 4, lid=False); s.blob((0, .60, 0), (.44, .16, .44), 'rope', n=9, k=4); [s.spike((.38 * math.cos(k), .62, .38 * math.sin(k)), (.56 * math.cos(k + .2), .84 + .05 * (k % 3), .56 * math.sin(k + .2)), .02, 'rope', n=3, steps=1) for k in range(9)]; [_at(s, (x, .66, z), lambda: (s.lathe([(.07, 0), (.12, .10), (.10, .26), (.03, .34)], ('bulb', 'neon', 'bulb')[k], n=8), s.tube([(0, -.04, 0), (0, .02, 0)], .06, 'brass', n=6))) for k, (x, z) in enumerate(((-.16, .05), (.14, -.12), (.08, .20)))]; [s.box((.68, .38, .1 + .29 * (j - 1)), (.05, .92, .26), 'plank', rot=(0, 3 * (j - 1), -20 - 2 * j)) for j in range(3)]


@prop(F, 64, n=2)
def MineCart(s, i):
    """A cart on its own bit of rail: 0 heaped with ore that hums, 1 with cushions in, to sit in. 1.7 long (along z). Paint, Crystal, Fabric."""
    mats(s, 99); [s.box((q * .38, .06, 0), (.07, .08, 2.2), 'steel') for q in (-1, 1)]; [s.box((0, .02, z), (1.1, .05, .18), 'plank') for z in (-.8, 0, .8)]; [s.tube([(q * .38 - .05, .22, z), (q * .38 + .05, .22, z)], .15, 'iron', n=9) for q in (-1, 1) for z in (-.42, .42)]; s.box((0, .34, 0), (.86, .10, 1.4), 'iron')
    P = lambda k, y: [(x * k, y, z * (.5 + .5 * k)) for x, z in ((-.46, -.80), (.46, -.80), (.46, .80), (-.46, .80))]; s.rings([P(.80, .40), P(1.12, 1.0)], 'enam', crease=20, cap1=False); s.rings([P(1.06, 1.0), P(.76, .42)], 'enam', crease=20, cap0=False); s.rings([P(1.16, .96), P(1.16, 1.06), P(1.05, 1.06), P(1.05, .96), P(1.16, .96)], 'brass', crease=20, cap0=False, cap1=False); bolts(s, [(q * .49, .72, z) for q in (-1, 1) for z in (-.5, 0, .5)], .04); r = np.random.default_rng(3)
    if i == 0:
        s.blob((0, .98, 0), (.46, .24, .74), 'rust', n=10, k=5, shape=lambda p: p * (1 + .12 * math.sin(p[0] * 15) * math.cos(p[2] * 11))); [s.gem((r.uniform(-.30, .30), 1.14, r.uniform(-.55, .55)), .07, .28, ('gold', 'crystal')[k % 2], n=5, rot=(r.uniform(-30, 30), 0, r.uniform(-30, 30))) for k in range(8)]
    else:
        cushion(s, (0, .62, 0), .74, .22, 1.2, 'cloth'); cushion(s, (0, .92, -.62), .74, .46, .16, 'cloth', rot=(-8, 0, 0)); cushion(s, (0, .92, .62), .74, .30, .16, 'cloth', rot=(8, 0, 0))


@prop(F, 64, ground=None)
def Walker(s):
    """The thing they're building in the shed: a walking excavator, eight metres of it, one leg on and one leg off, its lid open so you can see it thinking. Facing +z, its feet at y 0. 6 across. Paint, Fabric, Glow, Neon, Neon2, Glass."""
    mats(s, 99)
    s.rings([[(x * k, y, z * k2) for x, z in ((-1.7, -1.4), (1.7, -1.4), (2.0, -.6), (1.8, 1.3), (1.0, 1.8), (-1.0, 1.8), (-1.8, 1.3), (-2.0, -.6))] for y, k, k2 in ((3.4, .72, .72), (3.9, 1.0, 1.0), (5.3, 1.04, 1.02), (6.2, .84, .84))], 'enam', crease=25)
    s.box((0, 4.9, 1.72), (2.1, 1.1, .14), 'brass', bevel=.04); s.box((0, 4.9, 1.80), (1.84, .86, .04), 'glass'); [s.box((x, 4.9, 1.84), (.06, .86, .04), 'iron') for x in (-.45, .45)]; [(s.tube([(q * 1.35, 4.05, 1.4), (q * 1.45, 4.05, 1.8)], [.22, .30], 'brass', n=9), s.blob((q * 1.46, 4.05, 1.82), (.24, .24, .08), 'bulb', n=9, k=4)) for q in (-1, 1)]
    s.box((0, 6.55, -1.5), (3.0, .16, 2.6), 'enam', rot=(58, 0, 0), bevel=.03); s.tube([(1.2, 6.2, -.5), (1.2, 7.0, -1.2)], .06, 'steel', n=5)          # its lid up
    for k in range(5):
        s.tube([(-.9 + .45 * k, 6.1, -.2), (-.9 + .45 * k, 6.7 + .15 * (k % 2), -.2)], .15, ('bulb', 'neon', 'bulb', 'neon2', 'bulb')[k], n=8); s.tube([(-.9 + .45 * k, 6.05, -.2), (-.9 + .45 * k, 6.2, -.2)], .19, 'brass', n=8)
    gear(s, (-.6, 6.35, .55), .45, .12, 'copper', 10, (90, 0, 0)); gear(s, (.35, 6.40, .5), .55, .12, 'gold', 12, (90, 0, 0), spokes=5)
    # legs: the left one's on; the right one's lying about being welded
    s.box((0, 3.2, 0), (3.4, .5, 1.1), 'iron', bevel=.06); s.tube([(-1.75, 3.2, 0), (-2.35, 3.2, 0)], .55, 'brass', n=12); s.tube([(-2.05, 3.2, 0), (-2.35, 1.9, .6)], [.34, .30], 'enam', n=8); s.blob((-2.35, 1.8, .62), .42, 'steel', n=9, k=6); s.tube([(-2.35, 1.8, .62), (-2.2, .45, 0)], [.28, .24], 'enam', n=8); s.box((-2.2, .22, .25), (1.3, .44, 2.0), 'iron', bevel=.10); [s.spike((-2.2 + .42 * k, .20, 1.2), (-2.2 + .42 * k, .10, 1.65), .16, 'steel', n=5, steps=1) for k in (-1, 0, 1)]; s.tube([(-1.9, 2.8, .3), (-2.0, .9, .3)], .09, 'steel', n=5)
    s.tube([(1.75, 3.2, 0), (2.1, 3.2, 0)], .55, 'brass', n=12); [s.tube([(1.9, 3.1 + .2 * k, .1 * k), (2.5, 2.5 + .3 * k, .3 - .2 * k), (2.6, 2.1, .4 - .3 * k)], .035, ('neon', 'rubber', 'neon2')[k], n=4) for k in range(3)]
    # what's holding it up meanwhile: trestles and chains
    for x, z in ((.6, 1.2), (1.6, -1.0), (.2, -1.2)):
        [s.tube([(x + a * .6, 0, z + b * .4), (x, 3.3, z)], .09, 'plank', n=4) for a, b in ((-1, -1), (1, -1), (0, 1))]; s.box((x, 1.3, z), (.9, .10, .6), 'plank')
    # arms: a scoop on one side, a drill on the other
    s.blob((2.05, 5.0, .2), .55, 'brass', n=9, k=6); s.tube([(2.05, 5.0, .2), (2.9, 4.3, 1.4)], [.28, .22], 'enam', n=8); s.blob((2.9, 4.3, 1.4), .32, 'steel', n=8, k=5); s.tube([(2.9, 4.3, 1.4), (2.6, 4.0, 2.6)], .24, 'enam2', n=8)
    with s.at((2.6, 4.0, 2.6), (90, 0, 0)):
        s.lathe([(.55, 0), (.60, .25), (.42, .7), (.22, 1.4), (.02, 1.9)], 'steel', n=10); helix(s, lambda t: np.interp(t, [0, 1], [.50, .05]), lambda t: np.interp(t, [0, 1], [.70, .12]), .2, 1.8, 3, .14, 'gold', 30)
    s.blob((-2.05, 5.0, .2), .55, 'brass', n=9, k=6); s.tube([(-2.05, 5.0, .2), (-3.0, 4.6, 1.0)], [.28, .22], 'enam', n=8); s.blob((-3.0, 4.6, 1.0), .32, 'steel', n=8, k=5); s.tube([(-3.0, 4.6, 1.0), (-2.9, 3.3, 2.0)], .22, 'enam2', n=8)
    with s.at((-2.9, 3.0, 2.2), (30, 0, 0)):
        s.rings([[(.75 * math.cos(a) * k, .8 * math.sin(a) * k - .2, z) for a in np.linspace(math.pi, TAU, 7)] for z, k in ((-.6, .6), (-.4, 1), (.7, 1.05))], 'steel', closed=False, crease=40, cap0=False, cap1=False); s.rings([[(.72 * math.cos(a) * k, .77 * math.sin(a) * k - .2, z) for a in np.linspace(math.pi, TAU, 7)[::-1]] for z, k in ((-.58, .6), (-.4, 1), (.7, 1.05))], 'iron', closed=False, crease=40, cap0=False, cap1=False); [s.spike((x, -.2 - .8 * math.sqrt(max(0, 1 - (x / .78) ** 2)), .65), (x, -.25 - .8 * math.sqrt(max(0, 1 - (x / .78) ** 2)), 1.05), .10, 'gold', n=4, steps=1) for x in (-.5, 0, .5)]
    [s.tube([(q * .9, 5.9, -1.35), (q * .9, 7.6, -1.7)], [.20, .24], 'iron', n=8) for q in (-1, 1)]


@prop(F, 64, ground=None)
def WalkerLeg(s):
    """Its other leg, lying on trestles, half its skin off. 4 long (along x), 1.5 high. Paint, Neon, Glow."""
    mats(s, 99)
    for x in (-1.3, 1.2):
        [s.tube([(x, 0, q * .7), (x, .86, q * .1)], .07, 'plank', n=4) for q in (-1, 1)]; s.box((x, .88, 0), (.16, .10, 1.3), 'plank')
    s.tube([(-1.9, 1.2, 0), (-.2, 1.2, 0)], [.34, .30], 'enam', n=8); s.blob((0, 1.22, 0), .42, 'steel', n=9, k=6); s.tube([(0, 1.2, 0), (1.5, 1.2, 0)], .10, 'steel', n=6); [s.tube([(.3 + .28 * k, 1.2 + .20 * math.cos(k), .20 * math.sin(k)), (.58 + .28 * k, 1.2 + .20 * math.cos(k + 1), .20 * math.sin(k + 1))], .028, ('neon', 'rubber')[k % 2], n=4) for k in range(4)]; [gear(s, (.6 + .4 * k, 1.2, 0), .24, .08, ('brass', 'copper')[k % 2], 9, (0, 90, 0)) for k in range(3)]; s.box((1.95, 1.2, 0), (.44, 1.3, 1.5), 'iron', bevel=.08); s.box((.8, .10, 1.0), (1.6, .05, .7), 'enam', rot=(4, 12, 0)); s.box((-2.0, 1.25, 0), (.22, .9, .9), 'brass', bevel=.05)


@prop(F, 64, n=2, ground=None)
def ChainHoist(s, i):
    """A hook on a chain from a trolley, the trolley's rail at y 0: 0 5 down with an engine block on it, 1 3 down with nothing. Paint, Glow."""
    mats(s, 99); s.box((0, -.10, 0), (.70, .24, .60), 'enam', bevel=.03); [s.tube([(q * .22, .02, p * .34), (q * .22, .02, p * .24)], .12, 'iron', n=8) for q in (-1, 1) for p in (-1, 1)]; L = (4.4, 2.8)[i]; n = int(L / .30)
    [s.ringtube((0, -.24 - .30 * (k + .5), 0), .13, .035, 'steel', n=7, k=3, rot=(0, 90 * (k % 2), 0), sx=.62) for k in range(n)]; y = -.24 - .30 * n; s.box((0, y - .12, 0), (.34, .30, .22), 'thazard', bevel=.02); s.tube(bend([(0, y - .28, 0), (0, y - .52, 0), (.18, y - .66, 0), (.26, y - .48, 0)], 6), .045, 'steel', n=5)
    if i == 0:
        y -= .62; [s.tube([(0, y + .10, 0), (q * .55, y - .55, p * .3)], .022, 'steel', n=3) for q in (-1, 1) for p in (-1, 1)]; s.box((0, y - 1.0, 0), (1.6, .9, .9), 'enam', bevel=.06); [s.tube([(-.5 + .33 * k, y - .55, 0), (-.5 + .33 * k, y - .30, 0)], .12, 'steel', n=8) for k in range(4)]; gear(s, (-.88, y - 1.0, 0), .40, .10, 'brass', 11, (0, 90, 0)); [s.tube(bend([(-.45 + .3 * k, y - 1.1, .45), (-.45 + .3 * k, y - 1.2, .75), (-.35 + .3 * k, y - 1.6, .75)], 4), .06, 'copper', n=5) for k in range(4)]


@prop(F, 64, n=3)
def Engine(s, i):
    """Something that hums in a corner: 0 a boiler on end, 2.4 high, with a fire in it; 1 a dynamo, 1.6 long, its coils lit; 2 a pump with a wheel as high as you. Paint, Glow, Neon."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.62, 0), (.66, .12), (.56, .22), (.56, 1.70), (.44, 1.98), (.20, 2.10), (.18, 2.7)], 'enam', n=13); [s.belt((0, y, 0), .57, .57, .08, .03, 'brass', n=13) for y in (.34, 1.0, 1.62)]; s.box((0, .60, .52), (.46, .36, .12), 'iron', bevel=.02); s.box((0, .60, .585), (.34, .22, .02), 'molten'); [s.box((-.10 + .10 * k, .60, .60), (.03, .22, .02), 'iron') for k in range(3)]
        with front(s, 0):
            gauge(s, 0, 1.32, .15, -.55, -30); wheel(s, (-.52, 1.30, -.24), .14)
        s.tube(bend([(.5, 1.5, 0), (.80, 1.6, 0), (.84, 1.2, 0), (.84, 0, 0)], 6), .055, 'copper', n=6); s.rings([s.ring((0, 2.7 + h, 0), q, q, 8) for q, h in ((.30, 0), (.30, .05), (.03, .24))], 'iron', crease=20)
    elif i == 1:
        s.box((0, .10, 0), (1.7, .20, .90), 'iron', bevel=.03); s.tube([(-.55, .62, 0), (.55, .62, 0)], .46, 'enam', n=14); [s.belt((x, .62, 0), .47, .47, .07, .03, 'brass', n=14, tilt=(0, 0, 90)) for x in (-.5, .5)]; [s.belt((x, .62, 0), .465, .465, .05, .02, 'neon', n=14, tilt=(0, 0, 90)) for x in (-.22, 0, .22)]; s.tube([(.55, .62, 0), (.92, .62, 0)], .07, 'steel', n=6); gear(s, (.86, .62, 0), .32, .08, 'brass', 10, (0, 90, 0), spokes=5); s.box((-.1, 1.16, 0), (.50, .20, .36), 'walnut', bevel=.02); [s.tube([(-.24 + .14 * k, 1.26, 0), (-.24 + .14 * k, 1.42, 0)], .045, ('bulb', 'neon', 'bulb')[k], n=6) for k in range(3)]
    else:
        gear(s, (-.35, .92, 0), .90, .14, 'enam', 20, spokes=6); s.box((.35, .20, 0), (1.5, .40, .70), 'iron', bevel=.03); _at(s, (.65, .40, 0), lambda: s.lathe([(.26, 0), (.28, .10), (.28, .90), (.20, 1.10), (.12, 1.16)], 'copper', n=11)); s.tube([(.65, 1.5, 0), (.65, 1.9, 0)], .05, 'steel', n=5); s.tube([(-.35, .92, .12), (-.10, 1.30, .14), (.65, 1.90, .10)], .055, 'brass', n=5); s.box((-.35, .40, .16), (.16, .90, .16), 'iron'); s.tube(bend([(.9, .7, 0), (1.25, .7, 0), (1.3, .4, 0), (1.3, 0, 0)], 5), .09, 'copper', n=6)
        with front(s, .02):
            gauge(s, -.65, 1.05, .13, -.27, 50)


@prop(F, 64, ground=None)
def FireDrum(s):
    """An oil drum with holes punched in it and a fire inside. Its flames are the game's ('fire', .9 up). Paint, Glow."""
    mats(s, 99); s.lathe([(.36, 0), (.38, .04), (.36, .08), (.36, .44), (.38, .47), (.36, .50), (.36, .90), (.38, .92)], 'rust', n=12, cap1=False); lining(s, [[(q * math.sin(TAU * k / 12), y, q * math.cos(TAU * k / 12)) for k in range(12)] for q, y in ((.36, .92), (.33, .90), (.33, .70))], 'night', lambda c: (0, 1.0, 0), closed=True); s.tube([(0, .68, 0), (0, .74, 0)], .33, 'molten', n=12); [s.box((.365 * math.sin(a), y, .365 * math.cos(a)), (.10, .14, .03), 'molten', rot=(0, math.degrees(a), 0)) for k, a in enumerate(np.arange(6) * TAU / 6) for y in (.24 + .32 * (k % 2),)]; [s.tube([(-.2, .74, -.1 + .1 * k), (.22, .98, .05 - .1 * k)], .04, 'walnut', n=5) for k in range(3)]


# ------------------------------------------------------------------ the quay
@prop(F, 64, n=2, ground=None)
def PaddleTub(s, i):
    """A tub with a paddle wheel on its tail, to sit two, 2.6 long, its waterline at y 0, facing +z: 0 a bath, 1 half a barrel with a duck's opinion of itself. Paint, Fabric, Glow."""
    mats(s, 99); O = [(.72 * math.sin(a) * (1 - .15 * max(0, math.cos(a))), 1.15 * math.cos(a)) for a in np.arange(12) * TAU / 12]; m = ('enam', 'plank')[i]; s.rings([[(x * k, y, z * k) for x, z in O] for y, k in ((-.30, .62), (-.15, .84), (.30, 1.0), (.52, 1.04), (.52, .94), (.30, .90), (.02, .78))], [m, m, m, 'brass', m, m], crease=50); [s.box((0, .28, z), (1.24, .07, .34), 'plank') for z in (-.45, .30)]; [cushion(s, (0, .34, z), 1.0, .08, .30, 'cloth') for z in (-.45, .30)]
    for q in (-1, 1):                           # the wheel at its back
        s.ringtube((q * .34, .22, -1.36), .42, .035, 'brass', n=12, k=4, rot=(0, 90, 0))
    [s.box((0, .22 + .34 * math.sin(a), -1.36 + .34 * math.cos(a)), (.74, .20, .03), 'enam2', rot=(-math.degrees(a) + 90, 0, 0)) for a in np.arange(6) * TAU / 6]; [s.tube([(q * .40, .40, -1.0), (q * .40, .22, -1.36)], .03, 'iron', n=4) for q in (-1, 1)]
    if i == 0:
        s.tube(bend([(0, .5, 1.05), (0, 1.0, 1.2), (0, 1.1, .9), (0, .9, .75)], 5), .05, 'copper', n=6); wheel(s, (0, .62, .72), .16, 'enam2', (30, 180, 0)); s.tube([(.5, .5, -.8), (.5, 1.5, -.8)], .03, 'brass', n=4); s.blob((.5, 1.6, -.8), (.10, .13, .10), 'bulb', n=7, k=4)
    else:
        s.tube(bend([(0, .4, 1.0), (0, .95, 1.22), (0, 1.35, 1.10)], 4), [.22, .18, .16, .15, .17], 'enam', n=8); s.blob((0, 1.45, 1.12), (.23, .21, .24), 'enam', n=9, k=6); s.box((0, 1.40, 1.40), (.18, .07, .22), 'brass', bevel=.02); [s.blob((q * .11, 1.52, 1.28), .045, 'bulb', n=6, k=4) for q in (-1, 1)]; _at(s, (0, 1.62, 1.08), lambda: s.lathe([(.22, 0), (.22, .02), (.12, .03), (.11, .16)], 'hide', n=9))


@prop(F, 64, ground=None)
def QuayCrane(s):
    """A crane on the quay, its arm out over -x to 6, 7.5 high, a net of barrels on its hook. Paint, Glow, Fabric."""
    mats(s, 99); s.lathe([(1.2, 0), (1.25, .20), (.9, .30), (.9, .55)], 'iron', n=12); s.box((.2, 1.35, 0), (2.0, 1.6, 1.7), 'enam', bevel=.08); s.box((-.55, 1.55, .87), (.7, .8, .03), 'glass'); s.box((.2, 2.22, 0), (2.3, .16, 2.0), 'enam2'); lattice(s, (-.2, 2.2, 0), (-5.8, 7.2, 0), .9, .4, 8, chord='brass', r=.07, rb=.04); s.tube([(1.0, 2.2, 0), (1.0, 4.4, 0)], .10, 'iron', n=5); s.tube([(1.0, 4.4, 0), (-5.6, 7.3, 0)], .03, 'steel', n=3); s.box((1.5, 1.2, 0), (.9, 1.1, 1.3), 'iron', bevel=.05); gear(s, (-5.8, 7.2, 0), .34, .14, 'copper', 10, spokes=5)
    s.tube([(-5.8, 7.0, 0), (-5.8, 4.2, 0)], .03, 'steel', n=3); s.box((-5.8, 4.1, 0), (.26, .3, .2), 'thazard'); [s.tube([(-5.8, 4.0, 0), (-5.8 + a * .8, 2.7, b * .7)], .03, 'rope', n=3) for a in (-1, 1) for b in (-1, 1)]; s.box((-5.8, 2.35, 0), (1.9, .08, 1.7), 'plank'); [_at(s, (-5.8 + a * .42, 2.39, b * .40), lambda: (s.lathe([(.30, 0), (.38, .38), (.30, .76)], 'walnuty', n=9), [s.belt((0, y, 0), .34, .34, .05, .02, 'iron', n=9) for y in (.14, .62)])) for a in (-1, 1) for b in (-1, 1)]; s.tube([(.9, 2.3, .8), (.9, 3.1, .8)], .10, 'iron', n=6); s.tube([(-1.0, 2.0, .9), (-1.2, 2.0, 1.1)], [.10, .16], 'brass', n=7); s.blob((-1.22, 2.0, 1.12), (.12, .12, .06), 'bulb', n=7, k=3)


@prop(F, 64, n=3)
def Dockside(s, i):
    """0 a bollard with a rope round it, 1 floats, a net and a lantern hung on a post, 2 a row of oars, a hook and a life ring. Paint, Fabric, Glow."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.26, 0), (.28, .06), (.18, .12), (.17, .52), (.28, .60), (.26, .70), (.10, .76)], 'iron', n=10); [s.ringtube((0, .20 + .07 * k, 0), .22, .04, 'rope', n=11, k=4, rot=(90, 0, 0)) for k in range(4)]; s.tube(bend([(.20, .20, .1), (.5, .05, .3), (.9, .03, .2), (1.1, .03, -.2)], 6), .04, 'rope', n=4)
    elif i == 1:
        s.tube([(0, 0, 0), (0, 2.6, 0)], [.10, .08], 'walnuty', n=6); s.tube([(0, 2.4, 0), (.6, 2.5, 0)], .05, 'walnut', n=5); s.tube([(.55, 2.48, 0), (.55, 2.2, 0)], .012, 'rope', n=3); s.blob((.55, 2.06, 0), (.12, .15, .12), 'bulb', n=7, k=4); s.belt((.55, 2.18, 0), .10, .10, .05, .02, 'brass', n=7); s.sheet(lambda u, v: vec(-.10 - .55 * u, 2.2 - 1.5 * v + .35 * u, .12 + .14 * math.sin(u * 5 + v * 3)), 4, 6, .02, 'rope'); [s.blob((-.25 - .14 * (k % 3), 1.8 - .36 * k, .24), (.13, .15, .13), ('enam', 'cream', 'enam2')[k % 3], n=7, k=5) for k in range(5)]
    else:
        [s.box((q * .8, .6, 0), (.10, 1.2, .10), 'plank') for q in (-1, 1)]; s.box((0, 1.1, 0), (1.9, .10, .14), 'plank'); s.box((0, .35, 0), (1.9, .10, .14), 'plank')
        for k in range(4):
            x = -.55 + .30 * k; s.tube([(x, .02, .16), (x + .04, 1.9, -.04)], .028, 'plank', n=5); s.box((x + .045, 2.0, -.05), (.17, .50, .03), ('enam', 'enam2')[k % 2])
        s.ringtube((.62, .72, .16), .26, .075, 'cream', n=12, k=5); [s.belt((.62 + .26 * math.cos(a), .72 + .26 * math.sin(a), .16), .09, .09, .10, .02, 'enam', n=6, tilt=(0, 0, math.degrees(a))) for a in np.arange(4) * TAU / 4]


@prop(F, 64)
def SteamTub(s):
    """A vat cut down to sit in, 3 across: hot, lit from below, a step up to it, taps. Seats for five round the inside, .5 up. Paint, Glow, Neon."""
    mats(s, 99); n = 16; R = lambda r, y: [(r * math.sin(TAU * k / n), y, r * math.cos(TAU * k / n)) for k in range(n)]; s.rings([R(1.45, 0), R(1.52, .40), R(1.50, .92), R(1.58, .98), R(1.58, 1.08), R(1.36, 1.08), R(1.36, .60), R(1.02, .56), R(1.02, .20)], ['copper', 'copper', 'brass', 'brass', 'brass', 'copper', 'copper', 'copper'], crease=30, cap0=False); s.tube([(0, .86, 0), (0, .90, 0)], 1.36, 'spirit', n=n); [s.belt((0, y, 0), 1.52, 1.52, .09, .03, 'iron', n=n) for y in (.22, .72)]; bolts(s, [(1.55 * math.sin(a), .47, 1.55 * math.cos(a)) for a in np.arange(12) * TAU / 12], .05, 'brass')
    s.box((0, .16, 1.72), (1.2, .32, .44), 'plank'); s.box((0, .34, 1.62), (1.1, .06, .30), 'plank'); s.tube(bend([(-.35, 1.05, -1.5), (-.35, 1.6, -1.5), (-.35, 1.7, -1.3), (-.35, 1.5, -1.12)], 5), .06, 'brass', n=6); s.tube(bend([(.35, 1.05, -1.5), (.35, 1.6, -1.5), (.35, 1.7, -1.3), (.35, 1.5, -1.12)], 5), .06, 'brass', n=6); [wheel(s, (q * .35, 1.32, -1.56), .13, ('enam', 'neon')[q > 0], BACK) for q in (-1, 1)]; s.tube([(-.35, 0, -1.62), (-.35, 1.1, -1.52)], .07, 'copper', n=6); s.tube([(.35, 0, -1.62), (.35, 1.1, -1.52)], .07, 'copper', n=6)


# ------------------------------------------------------------------ the pit
@prop(F, 64, n=3)
def PitGear(s, i):
    """0 a corner post for the ring, 3 high, with a lamp in a cage and a chain's hook; 1 a bag of ingots to hit, on a frame; 2 a board for the odds, 2.6 across and 3 high. Paint, Glow, Neon, Neon2, Fabric."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.30, 0), (.32, .10), (.16, .18)], 'iron', n=9); s.tube([(0, .1, 0), (0, 2.5, 0)], .12, 'thazard', n=8); s.tube([(0, .75, 0), (0, 1.35, 0)], .17, 'enam', n=9); s.lathe([(.16, 2.48), (.18, 2.56), (.12, 2.60)], 'brass', n=8); s.blob((0, 2.78, 0), (.15, .20, .15), 'bulb', n=8, k=5); [s.tube(bend([(.15 * math.cos(a), 2.58, .15 * math.sin(a)), (.19 * math.cos(a), 2.80, .19 * math.sin(a)), (0, 3.04, 0)], 4), .014, 'iron', n=3) for a in np.arange(4) * TAU / 4]; [s.ringtube((0, y, .17), .06, .018, 'steel', n=8, k=3) for y in (.62, 1.05, 1.48)]
    elif i == 1:
        [s.tube([(q * .7, 0, -.4), (q * .5, 2.3, 0)], .055, 'iron', n=5) for q in (-1, 1)]; s.tube([(-.55, 2.3, 0), (.55, 2.3, 0)], .055, 'iron', n=5); s.tube([(-.7, .05, -.4), (.7, .05, -.4)], .05, 'iron', n=4); s.tube([(0, 2.28, 0), (0, 1.85, 0)], .022, 'steel', n=4); s.lathe([(.24, .55), (.28, .65), (.27, 1.70), (.20, 1.85), (.05, 1.90)], 'cloth', n=11); [s.belt((0, y, 0), .28, .28, .07, .015, 'hide', n=11) for y in (.80, 1.55)]; s.box((.05, 1.2, .27), (.26, .24, .02), 'enam', rot=(0, 10, 8))
    else:
        [s.tube([(q * 1.2, 0, 0), (q * 1.2, 3.0, 0)], .06, 'brass', n=6) for q in (-1, 1)]; s.box((0, 1.95, 0), (2.5, 1.9, .12), 'enam', bevel=.03); s.box((0, 1.90, .065), (2.24, 1.50, .02), 'night'); [s.box((-.55, 2.42 - .30 * k, .08), (.9 - .12 * (k % 3), .07, .012), ('cream', 'bulb', 'cream', 'neon')[k]) for k in range(4)]; [s.box((.62, 2.42 - .30 * k, .08), (.34, .10, .012), ('neon2', 'neon', 'bulb', 'neon2')[k]) for k in range(4)]; [s.blob((-1.1 + .275 * k, 2.94, .04), .06, 'bulb', n=5, k=3) for k in range(9)]


@prop(F, 64, ground=None)
def YardRing(s):
    """The practice yard's ring, let into its floor: 17 across and as thick as a coin. A cog in the middle, a wheel of painted plates, a band of hazard stripes, lamps set in the brass. Paint, Fabric, Glow; @Hazard, Plate2."""
    mats(s, 2.2); n = 48; P = lambda r, a, y=.03: (r * math.sin(a), y, r * math.cos(a))

    def band(r0, r1, pick, y=.03):
        """A flat ring of plates, painted by which one it is."""
        Q = {}
        for k in range(n):
            a, b = TAU * k / n, TAU * (k + 1) / n; Q.setdefault(pick(k), []).append([P(r0, a, y), P(r1, a, y), P(r1, b, y), P(r0, b, y)])
        for m, L in Q.items():
            V = [p for q in L for p in q]; s.mesh(np.array(V), [(4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3) for k in range(len(L))], m, orient=False, crease=1)
    band(1.9, 4.6, lambda k: ('enam', 'enam', 'cream', 'cream')[k % 4]); band(4.6, 4.95, lambda k: 'brass', .035); band(4.95, 7.7, lambda k: ('thazard', 'tplate2', 'tplate2', 'tplate2')[k // 3 % 4]); band(7.7, 8.4, lambda k: 'brass', .035)
    gear(s, (0, .03, 0), 1.95, .05, 'brass', 14, spokes=6, rot=(90, 0, 0)); s.tube([(0, 0, 0), (0, .06, 0)], .62, 'enam2', n=12)
    for k in range(16):
        a = TAU * (k + .5) / 16; s.blob(P(8.05, a, .045), (.17, .06, .17), 'bulb', n=8, k=3)
    for q in (-1, 1):                           # where the two of them stand: a chalked cross in a circle
        [s.box((0, .045 if b > 0 else .041, q * 6.2), (1.1, .02, .16), 'cream', rot=(0, b, 0)) for b in (45, -45)]; s.mesh(np.array([(r * math.sin(a), .05, q * 6.2 + r * math.cos(a)) for a in np.linspace(0, TAU, 21)[:-1] for r in (.95, 1.10)]), [(2 * k, 2 * k + 1, (2 * k + 3) % 40, (2 * k + 2) % 40) for k in range(20)], 'cream', orient=False, crease=1)


# ------------------------------------------------------------------ the crown, the dock, the nest
@prop(F, 64)
def Periscope(s):
    """A periscope on a turning post, for looking at everybody, 1.9 high. Paint, Glow."""
    mats(s, 99); s.lathe([(.32, 0), (.34, .08), (.14, .16)], 'iron', n=10); s.tube([(0, .12, 0), (0, .95, 0)], .09, 'brass', n=8); s.tube([(0, .9, 0), (0, 1.7, 0)], .15, 'enam', n=10); s.tube([(0, 1.62, -.10), (0, 1.66, .46)], [.16, .20], 'enam', n=10); s.tube([(0, 1.66, .44), (0, 1.665, .50)], .21, 'brass', n=10); s.tube([(0, 1.664, .49), (0, 1.668, .51)], .16, 'glass', n=10); [s.tube([(q * .08, 1.30, -.12), (q * .08, 1.30, -.30)], .05, 'rubber', n=7) for q in (-1, 1)]; [s.tube([(q * .14, 1.0, -.02), (q * .42, .94, -.14)], .03, 'brass', n=5) or s.tube([(q * .34, .955, -.11), (q * .46, .93, -.155)], .045, 'rubber', n=6) for q in (-1, 1)]; gear(s, (.18, 1.45, 0), .12, .04, 'copper', 9, (0, 90, 0))


@prop(F, 64, ground=None)
def Airship(s):
    """What's moored at the dock: 19 m of patched gasbag with a hull slung under it, its nose to +z, the hull's deck at y 0. Paint, Fabric, Glow, Glass, Neon2."""
    mats(s, 99); R = [(-9.8, .3), (-8.6, 1.5), (-6, 2.7), (-2, 3.4), (2.5, 3.4), (6.4, 2.6), (8.6, 1.4), (9.6, .3)]; n = 14; ring = lambda z, r: [(r * math.sin(TAU * k / n), 7.4 + r * .92 * math.cos(TAU * k / n), z) for k in range(n)]
    s.rings([ring(*q) for q in R], ['enam', 'cloth', 'enam', 'cloth', 'enam', 'cloth', 'enam'], crease=50); [s.ringtube((0, 7.4, z), r + .03, .06, 'rope', n=18, k=3, sy=.92) for z, r in ((-6, 2.72), (-2, 3.42), (2.5, 3.42), (6.4, 2.62))]; s.spike((0, 7.4, 9.5), (0, 7.4, 11.2), .22, 'brass', n=7, steps=1)
    for a in (0, 90, 180, 270):                 # fins
        with s.at((0, 7.4, 0), (0, 0, a)):
            s.mesh(np.array([(0, .8, -6.6), (0, 3.6, -9.0), (0, 3.7, -10.4), (0, .6, -9.6), (.10, .8, -6.6), (.10, 3.6, -9.0), (.10, 3.7, -10.4), (.10, .6, -9.6)]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], 'enam2')
    # the hull
    H = lambda z, w, d: [(w * a, -d + (d + .9) * b, z) for a, b in ((-1, 1), (-.96, .5), (-.66, .12), (0, 0), (.66, .12), (.96, .5), (1, 1))]; s.rings([H(z, w, d) for z, w, d in ((-4.6, 1.2, .5), (-3.6, 1.6, .9), (0, 1.75, 1.05), (3.0, 1.45, .95), (4.8, .30, .30))], 'plank', closed=False, cap0=False, cap1=False, crease=40); s.rings([[(x * .95, y, z) for x, y, z in H(z, w, d)][::-1] for z, w, d in ((-4.6, 1.2, .5), (-3.6, 1.6, .9), (0, 1.75, 1.05), (3.0, 1.45, .95), (4.8, .30, .30))], 'walnut', closed=False, cap0=False, cap1=False, crease=40)
    s.rings([[(q * w, 0, z) for q in (-1, 1)] + [(q * w, -.08, z) for q in (1, -1)] for z, w in ((-4.5, 1.15), (-3.6, 1.5), (0, 1.65), (3.0, 1.36), (4.6, .35))], 'plank', crease=20); s.box((0, .3, -4.6), (2.4, 1.5, .12), 'enam'); s.box((0, .55, -4.68), (1.5, .6, .03), 'bulb'); [s.tube([(q * w, .95, z) for z, w in ((-4.6, 1.2), (-3.6, 1.6), (0, 1.75), (3.0, 1.45), (4.8, .30))], .07, 'brass', n=5) for q in (-1, 1)]
    for q in (-1, 1):
        for z, w in ((-3.4, 1.6), (0, 1.74), (2.8, 1.48)):
            s.tube([(q * w, .9, z), (q * 1.9, 4.7, z * 1.15)], .04, 'rope', n=3)
        s.tube([(q * 1.6, -.2, -2.4), (q * 2.7, -.1, -2.6)], .10, 'iron', n=5); s.tube([(q * 2.7, -.1, -3.2), (q * 2.7, -.1, -2.1)], [.30, .36], 'brass', n=9); [s.box((q * 2.7, -.1, -3.28), (.16, 1.5, .05), 'plank', rot=(0, 20, 60 * k + 20 * q)) for k in range(3)]
    wheel(s, (0, 1.1, -3.6), .42, 'walnut', BACK); s.box((0, .5, -3.6), (.3, 1.0, .3), 'walnuty'); [s.blob((q * 1.75, 1.25, z), (.12, .16, .12), 'bulb', n=7, k=4) for q in (-1, 1) for z in (-1.8, 1.5)]


@prop(F, 64, ground=None)
def SkyTub(s):
    """The little one you can take out: a bath under a bag of hot air and a burner made from a kettle; its floor at y 0, room for four. 6.4 high. Paint, Fabric, Glow."""
    mats(s, 99); O = [(1.05 * math.sin(a), 1.45 * math.cos(a)) for a in np.arange(14) * TAU / 14]; s.rings([[(x * k, y, z * k) for x, z in O] for y, k in ((-.35, .70), (-.05, .92), (.85, 1.0), (.98, 1.06), (.98, .96), (.85, .93), (.02, .86))], ['enam', 'enam', 'brass', 'brass', 'enam', 'enam'], crease=45); s.rings([[(x * .88, y, z * .88) for x, z in O] for y in (0, .03)], 'plank')
    [s.blob((q * .62, -.40, p * .85), (.14, .18, .14), 'brass', n=7, k=4) for q in (-1, 1) for p in (-1, 1)]; n = 14; B = [(.75, 2.9), (1.7, 3.9), (2.35, 5.2), (2.4, 6.4), (1.9, 7.5), (1.0, 8.2), (.1, 8.4)]
    s.rings([[(r * math.sin(TAU * k / n), y, r * math.cos(TAU * k / n)) for k in range(n)] for r, y in B], ['cloth', 'enam', 'cloth', 'enam', 'cloth', 'enam'], cap0=False, crease=50); [s.tube([(q * .95, .95, p * .9), (q * .62, 2.95, p * .5)], .03, 'rope', n=3) for q in (-1, 1) for p in (-1, 1)]; s.ringtube((0, 2.92, 0), .78, .05, 'brass', n=14, k=4, rot=(90, 0, 0)); _at(s, (0, 2.0, 0), lambda: (s.lathe([(.10, 0), (.22, .06), (.24, .22), (.10, .32)], 'copper', n=9), s.blob((0, .44, 0), (.14, .24, .14), 'molten', n=7, k=5))); [s.tube([(0, 2.1, 0), (q * .8, 2.4, 0)], .025, 'iron', n=4) for q in (-1, 1)]
    for a in np.arange(6) * TAU / 6:
        s.blob((2.42 * math.sin(a), 5.9, 2.42 * math.cos(a)), .10, 'bulb', n=6, k=4)


@prop(F, 64, ground=None)
def NestTop(s):
    """What's over the crow's nest: a ring of poles round the drill, a tin umbrella with a beacon's cage, r 7.6, its floor at y 0. @Copper; Paint, Glow, Neon2."""
    mats(s, 8); n = 12; [s.tube([(7.4 * math.sin(a), 0, 7.4 * math.cos(a)), (7.4 * math.sin(a), 3.6, 7.4 * math.cos(a))], .09, 'brass', n=5) for a in np.arange(n) * TAU / n]; R = lambda r, y: [(r * math.sin(TAU * k / 24), y, r * math.cos(TAU * k / 24)) for k in range(24)]; s.rings([R(8.6, 3.3), R(7.4, 3.75), R(4.6, 4.7), R(4.3, 4.72)], 'tcopper', cap0=False, cap1=False, crease=40); lining(s, [R(8.6, 3.22), R(7.4, 3.65), R(4.6, 4.58), R(4.3, 4.6)], 'cloth', lambda c: (c[0], c[1] - 1, c[2]), closed=True, crease=40); s.rings([R(4.35, 4.6), R(4.5, 4.75), R(4.5, 5.2), R(4.3, 5.25)], 'brass', cap0=False, cap1=False, crease=25)
    for k in range(24):
        a = TAU * k / 24; k % 2 == 0 and s.blob((8.6 * math.sin(a), 3.16, 8.6 * math.cos(a)), (.13, .17, .13), 'bulb', n=6, k=4)
    for k in range(4):
        a = TAU * (k + .5) / 4; s.tube([(4.4 * math.sin(a), 5.1, 4.4 * math.cos(a)), (4.4 * math.sin(a), 6.6, 4.4 * math.cos(a))], .06, 'iron', n=4); s.blob((4.4 * math.sin(a), 6.8, 4.4 * math.cos(a)), .24, 'neon2', n=8, k=5)


# ------------------------------------------------------------------ what turns on the shaft's walls, and what comes out of them
@prop(F, 64, n=2, ground=None)
def WallCog(s, i):
    """A wheel on the shaft's wall, 0 9 across, 1 5.6, its back at z 0, turning about z. It's loose; what holds it is WallAxle. Paint, Glow."""
    mats(s, 99); r, n, k = ((4.5, 26, 8), (2.8, 18, 6))[i]; gear(s, (0, 0, .5), r, .55, ('brass', 'copper')[i], n, BACK, hub='enam', spokes=k); s.ringtube((0, 0, .82), r * .78, .08, 'enam', n=28, k=3); [s.blob((r * .78 * math.cos(a), r * .78 * math.sin(a), .85), .13, 'gold', n=5, k=3) for a in np.arange(k * 2) * TAU / (k * 2)]


@prop(F, 64, ground=None)
def WallAxle(s):
    """What a wall's wheel turns on: a plate, four stays, a cap with a lamp in it. Its back at z 0. Paint, Glow."""
    mats(s, 99); s.box((0, 0, .06), (1.8, 1.8, .16), 'iron', bevel=.05); bolts(s, [(a * .7, b * .7, .16) for a in (-1, 1) for b in (-1, 1)], .10, 'brass'); s.tube([(0, 0, .1), (0, 0, 1.15)], .34, 'steel', n=9); s.tube([(0, 0, 1.0), (0, 0, 1.25)], .55, 'enam', n=11); s.blob((0, 0, 1.28), (.28, .28, .14), 'bulb', n=9, k=4)


@prop(F, 64, ground=None)
def FanHouse(s):
    """A ventilator in the wall, 6 across, its back at z 0: a hoop, a cage, a lit throat. The blades are FanBlades. Paint, Glow."""
    mats(s, 99); s.tube([(0, 0, .02), (0, 0, .05)], 2.9, 'night', n=20); s.rings([[(r * math.cos(a), r * math.sin(a), z) for a in np.arange(20) * TAU / 20] for r, z in ((3.2, 0), (3.2, .9), (2.85, .95), (2.85, .1))], 'enam', cap0=False, cap1=False, crease=25); [s.tube([(r * math.cos(a), r * math.sin(a), 1.0) for r in (0, 3.0)], .05, 'brass', n=4) for a in np.arange(8) * TAU / 8]; [s.ringtube((0, 0, 1.0), r, .045, 'brass', n=22, k=3) for r in (1.0, 2.0, 3.0)]; [s.blob((3.05 * math.cos(a), 3.05 * math.sin(a), .92), .11, 'gold', n=5, k=3) for a in np.arange(10) * TAU / 10]; [s.blob((q * 3.4, 2.4, .5), (.2, .26, .2), 'bulb', n=7, k=4) for q in (-1, 1)]


@prop(F, 64, ground=None)
def FanBlades(s):
    """Its blades, 5.2 across, turning about z, at z .5. Paint."""
    mats(s, 99); s.tube([(0, 0, .2), (0, 0, .8)], .40, 'brass', n=9)
    for k in range(5):
        with s.at((0, 0, .5), (0, 0, 72 * k)):
            s.sheet(lambda u, v: vec((u - .5) * (.7 + 1.0 * v), .35 + 2.2 * v, (u - .5) * .55), 3, 4, .05, 'steel')


@prop(F, 64, ground=None)
def Spout(s):
    """A pipe out of the shaft's wall, 2 across, with a lip: gold comes out of it (GoldFall). Its back at z 0, its mouth at z 2.2. Paint."""
    mats(s, 99); s.box((0, 0, .08), (3.4, 3.4, .20), 'iron', bevel=.08); bolts(s, [(1.4 * math.cos(a), 1.4 * math.sin(a), .2) for a in np.arange(8) * TAU / 8], .14, 'brass'); s.tube([(0, 0, 0), (0, 0, 2.2)], 1.1, 'copper', n=14, cap1=False); s.ringtube((0, 0, 2.2), 1.12, .16, 'brass', n=16, k=5); s.tube([(0, -.15, 1.0), (0, -.15, 2.1)], .86, 'molten', n=12); s.belt((0, 0, 1.1), 1.14, 1.14, .24, .06, 'enam', n=14, tilt=(90, 0, 0)); wheel(s, (0, 1.5, 1.1), .55, 'enam', (90, 0, 0)); s.tube([(0, 1.0, 1.1), (0, 1.5, 1.1)], .10, 'iron', n=5)


@prop(F, 32, ground=None)
def GoldFall(s):
    """Ten metres of gold falling, 1.7 wide, from y 0 down. @Water."""
    mats(s, 99); n = 8; R = lambda y, k: [(.85 * k * math.sin(TAU * j / n), y, .42 * k * math.cos(TAU * j / n)) for j in range(n)]; s.rings([R(-10 * t, 1 - .10 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 5)], 'twater', cap0=False, cap1=False, crease=60)


@prop(F, 64, ground=None)
def ChainWheel(s):
    """What the bucket chain goes over, 1.8 across, on two legs that reach out of the wall behind it (its middle at the origin, the wall 3 back at -z). Paint."""
    mats(s, 99); gear(s, (0, 0, 0), .95, .30, 'brass', 12, BACK, spokes=5); [s.tube([(q * .4, 0, 0), (q * .5, -.6, -3.2)], .14, 'iron', n=5) for q in (-1, 1)]; s.tube([(0, 0, -.35), (0, 0, .35)], .14, 'steel', n=7); [s.tube([(q * .4, .2, 0), (q * .5, 1.0, -3.2)], .10, 'iron', n=4) for q in (-1, 1)]


@prop(F, 64, ground=None)
def ChainRun(s):
    """28 m of its chain, up at x -.9 and down at x .9, from y 0. Paint."""
    mats(s, 99)
    for q in (-1, 1):
        s.box((q * .9, 14, 0), (.10, 28, .10), 'iron'); [s.box((q * .9, .5 + k, 0), (.20, .34, .16), 'steel') for k in range(28)]


@prop(F, 64, ground=None)
def Bucket(s):
    """One of its buckets, full of gold. .9 across. Paint."""
    mats(s, 99); s.rings([[(x * k, y, z * k + .15) for x, z in ((-.40, -.30), (.40, -.30), (.40, .34), (-.40, .34))] for y, k in ((-.40, .70), (.30, 1.05))], 'enam', crease=20, cap1=False); s.blob((0, .28, .16), (.38, .16, .30), 'gold', n=8, k=4); s.box((0, .34, -.14), (.90, .10, .06), 'brass')
