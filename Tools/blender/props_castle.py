"""The castle and its grounds, and what towns put in their squares. Fronts face +Z. Tiles: @Wall, @Roof, @Trim, @Stone, @Gold, @Cloth (a banner's own
picture, 0..1 across it), @Symbol (a school's sign), @Bark, @Leaf, @Top, @Rock, @Water. Slots: Paint, Glass, Glow, Crystal, Petal, Leaf."""
import math

import numpy as np

from props import prop
from props_green import card, clump, flower, greens, rnd
from props_land import crag, lantern, puff, trunk
from props_town import beam, block, doorway, footing, panel, panes, quad, window
from people import dk, lt
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

K = 'Castle'


def mats(s, step=2.7):
    for n in ('Wall', 'Roof', 'Trim', 'Stone', 'Gold', 'Cloth', 'Symbol', 'Bark', 'Leaf', 'Top', 'Rock', 'Water'):
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('gold', 'metal', C(.98, .76, .28)); s.paint('iron', 'metal', C(.30, .29, .36)); s.paint('wood', 'wood', C(.52, .35, .21), grain='x'); s.paint('post', 'wood', C(.50, .33, .20), grain='y'); s.paint('dark', 'plain', C(.10, .08, .11)); s.paint('white', 'plain', C(.95, .92, .86), brush=.3); s.paint('stone', 'stone', C(.74, .71, .76), crack=3.0)
    s.paint('paint', 'plain', C(.95, .95, .95), slot='Paint', brush=.3); s.paint('cloth', 'cloth', C(.95, .95, .95), folds=3, slot='Paint'); s.paint('cream', 'cloth', C(.96, .92, .80), folds=3); s.paint('glass', 'glow', C(1, 1, 1), slot='Glass', cool=C(.72, .66, .70)); s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.78, .70, .66)); s.paint('crystal', 'gem', C(.92, .95, 1), slot='Crystal', glow=.6)
    s.paint('soil', 'plain', C(.40, .28, .20), brush=.7); s.paint('ember', 'glow', C(1, .5, .15), hot=C(1, .95, .6)); s.step = step


# ------------------------------------------------------------------ the gardens
@prop(K, 64, n=2)
def FlowerBed(s, i):
    """2 x 2 m of turned earth ringed with odd stones, planted thick."""
    greens(s); s.paint('soil', 'plain', C(.40, .28, .20), brush=.7); s.paint('stone', 'stone', C(.74, .71, .74), crack=3.0); r = np.random.default_rng(3 + i)
    s.rings([s.ring((0, y, 0), w, w, 12, power=3.2) for y, w in ((.02, 1.0), (.22, .92), (.30, .55), (.31, .02))], 'soil', cap0=False)
    for k in range(13):
        a = k * math.tau / 13; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .72; s.blob((q * .98 * math.cos(a), .10, q * .98 * math.sin(a)), (.24 + .05 * r.random(), .17 + .05 * r.random(), .20), 'stone', n=6, k=3, power=2.8, crease=25)
    for k in range(9):
        a = k * 2.4; d = .28 * math.sqrt(k + .5); flower(s, (d * math.cos(a), .24, d * math.sin(a)), r.uniform(.35, .75), r.uniform(.15, .22), (k + i) % 3)
    for k in range(4):
        a = k * 1.571 + .7; clump(s, (.60 * math.cos(a), .32, .60 * math.sin(a)), .20, n=6, b=3)


@prop(K, 64, n=2)
def GiantShroom(s, i):
    """A toadstool you can shelter under: 3.2 m tall and as wide."""
    s.paint('cap', 'mushroom', C(.96, .96, .96), slot='Cap'); s.paint('stalk', 'plain', C(.95, .90, .78), brush=.3); s.paint('gill', 'plain', C(.86, .78, .66)); s.paint('spot', 'plain', C(1, .99, .94))
    lx = (.18, -.25)[i]; s.rings([s.ring((lx * u, 2.3 * u, 0), w, w, 9) for u, w in ((-.03, .62), (.10, .48), (.35, .36), (.75, .30), (.95, .38))], 'stalk', cap0=False); s.rings([s.ring((lx * .75, 1.62, 0), .62, .62, 10), s.ring((lx * .8, 1.78, 0), .34, .34, 10)], 'gill', cap0=False)
    prof = [(.30, 2.12), (1.35, 1.98), (1.62, 2.06), (1.56, 2.36), (1.15, 2.86), (.60, 3.16), (0, 3.26)] if i == 0 else [(.30, 2.20), (1.0, 1.70), (1.22, 1.62), (1.14, 2.0), (.86, 2.7), (.52, 3.3), (.18, 3.72), (0, 3.78)]
    with s.at((lx, 0, 0), (0, 0, -6 * (-1) ** i)):
        s.lathe(prof[:2], 'gill', n=13, cap0=False, cap1=False); s.lathe(prof[1:], 'cap', n=13, cap0=False)
        for k in range(8):
            a = k * 2.4; u = .22 + .60 * ((k * 5) % 8) / 8; j = np.interp(u, np.linspace(0, 1, len(prof) - 2), [p[0] for p in prof[2:]]); y = np.interp(u, np.linspace(0, 1, len(prof) - 2), [p[1] for p in prof[2:]])
            s.blob((j * math.cos(a), y, j * math.sin(a)), (.21, .13, .21), 'spot', n=6, k=3)


@prop(K, 48, ground=None)
def VineStrand(s):
    """A hanging creeper, 2.5 m from y 0 down (the game stretches it)."""
    greens(s); P = bend([(0, 0, 0), (.10, -.8, .04), (-.08, -1.6, .03), (.03, -2.5, .06)], 7); s.tube(P, [.04, .036, .032, .03, .025, .02, .014, .005], 'bark', n=4)
    for k in range(11):
        u = (k + .5) / 11; p = np.array(P[0]) * 0 + [.08 * math.sin(u * 5), -2.45 * u, .05]
        with s.at(p, (20, -60 + 120 * (k % 2) + 15 * ((k * 3) % 4), 0)):
            card(s, [(0, 0), (.15, -.10), (.12, -.26), (0, -.38), (-.12, -.26), (-.15, -.10)], 'leaf', rot=(0, 180, 0), back=False, dome=.05)


@prop(K, 64)
def Planter(s):
    """A half-crate of a planter with a clipped bush and flowers spilling from it: 1.4 m."""
    greens(s); s.paint('wood', 'wood', C(.56, .37, .22), grain='x', planks=2); s.paint('iron', 'metal', C(.32, .30, .36)); s.paint('soil', 'plain', C(.36, .25, .18), brush=.6)
    s.rings([[(x * w, y, z * w) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .52), (.62, .70), (.62, .58), (.52, .56))], 'wood', cap0=False, cap1='soil', crease=20)
    for y, w in ((.14, .56), (.50, .67)):
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                s.box((0, y, w + .015), (2 * w + .06, .09, .04), 'iron')
    clump(s, (0, .98, 0), .50, n=9, b=5, squash=.95); clump(s, (.05, 1.52, 0), .26, n=7, b=4)
    for k in range(8):
        a = k * .785; flower(s, (.44 * math.cos(a), .52, .44 * math.sin(a)), .28 + .1 * (k % 2), .15, k % 2)


@prop(K, 48, n=2)
def Crystal(s, i):
    """A cluster of crystal growing out of the ground, 1.6 m; 1 floats (points at both ends)."""
    mats(s)
    if i == 0:
        for k, (x, z, h, r, lx, lz) in enumerate(((0, 0, 1.6, .30, .08, 0), (.34, .1, .95, .19, .30, .05), (-.30, .18, .80, .17, -.28, .12), (.05, -.34, .70, .16, .02, -.25), (-.18, -.22, .5, .12, -.2, -.2))):
            s.rings([[(x + lx * u + r * w * math.cos(a + k), h * u - .05, z + lz * u + r * w * math.sin(a + k)) for a in np.linspace(0, math.tau, 7)[:-1]] for u, w in ((0, .80), (.70, 1.0), (1.0, .03))], 'crystal', cap0=False, crease=10)
    else:
        s.rings([[(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, math.tau, 7)[:-1]] for y, r in ((-.8, .02), (-.32, .36), (.18, .42), (.8, .02))], 'crystal', cap0=False, crease=10)
        for a, y in ((.6, -.1), (3.4, .15)):
            s.gem((.5 * math.cos(a), y, .5 * math.sin(a)), .10, .42, 'crystal', n=5, rot=(0, 0, 20))


@prop(K, 64)
def Bench(s):
    """A garden bench: two split logs of legs, a slab seat, a curled back. 1.8 m."""
    mats(s)
    for q in (-1, 1):
        s.slab([(-.26, 0), (.24, 0), (.20, .40), (-.18, .42), (-.30, .98), (-.40, .96)], .12, 'post', c=(q * .72, 0, 0), rot=(0, -90, 0)); s.blob((q * .72, .98, -.36), .10, 'post', n=7, k=4)
    for k in range(3):
        s.box((0, .46, -.16 + .17 * k), (1.8, .07, .155), 'wood', rot=(0, 0, .8 * (-1) ** k), bevel=.02)
    for k in range(2):
        s.box((0, .66 + .20 * k, -.29 - .035 * k), (1.7 - .1 * k, .13, .05), 'wood', rot=(-12, 0, .7 * (-1) ** k), bevel=.02)


# ------------------------------------------------------------------ duels
@prop(K, 64)
def Pylon(s):
    """The stone at each end of a duel ring's line: a squat pillar carved like a gripping paw, gold about its wrist, a gem in the palm. .62 m."""
    mats(s); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((-.25, .36), (.02, .34), (.10, .25), (.30, .20), (.42, .23))], 'tstone', cap0=False, crease=30); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((.27, .225), (.33, .245), (.38, .225))], 'tgold', cap0=False, cap1=False, crease=30)
    for k in range(4):
        a = k * math.tau / 4 + .785; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .12 + [0, .38, 0], d * .29 + [0, .48, 0], d * .27 + [0, .60, 0], d * .17 + [0, .66, 0]], [.09, .085, .06, .01], 'tstone', n=5)
    s.gem((0, .54, 0), .13, .22, 'crystal', n=6)
