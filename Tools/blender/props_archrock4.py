"""World 2's hub, part 4 (family Archrock): what's in the town's rooms. Seats face +z; a piece for a wall has its back on z = 0 and faces +z; what hangs hangs from y 0.
@Cloth is a woven blanket, Fabric a plain one."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_archrock import F, TAU, mats
from props_archrock2 import star
from props_starfall2 import crescent
from props_green import card, clump, flower
from props_rooms import candle, open_book, shelf
from props_street import cog, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec


def cushion(s, p, w, h, d, mat, rot=(0, 0, 0)):
    s.blob(p, (w / 2, h / 2, d / 2), mat, n=8, k=5, power=3.2, rot=rot)


def two(s, V, faces, mat, off=.014, back=None):
    """Something as thin as cloth, seen from both sides: the same faces twice, a hair apart."""
    V = np.array(V, float); s.mesh(V, faces, mat, orient=False); N = np.zeros_like(V)
    for f in faces:
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); l = np.linalg.norm(n)
        for i in f:
            N[i] += n / (l + 1e-9)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; s.mesh(V - N * off, [f[::-1] for f in faces], back or mat, orient=False)


def leg4(s, w, d, h, r=.05, mat='pole', splay=.06):
    [s.tube([(a * w / 2, h, b * d / 2), (a * (w / 2 + splay), 0, b * (d / 2 + splay))], [r, r * .85], mat, n=5) for a in (-1, 1) for b in (-1, 1)]


def disc(s, p, r, h, mat, n=12, rot=(0, 0, 0)):
    with s.at(p, rot):
        s.tube([(0, 0, 0), (0, h, 0)], [r, r], mat, n=n)


def bottle(s, p, h=.32, r=.06, mat='glow', cork=True):
    p = np.array(p, float); s.tube([p, p + [0, h * .55, 0], p + [0, h * .72, 0], p + [0, h, 0]], [r, r, r * .42, r * .38], mat, n=6); cork and s.tube([p + [0, h, 0], p + [0, h * 1.12, 0]], [r * .34, r * .34], 'rope', n=5)


def jar(s, p, h=.30, r=.10, mat='glass', lid='brass', fill=None):
    p = np.array(p, float); s.tube([p, p + [0, h * .8, 0], p + [0, h, 0]], [r, r, r * .8], mat, n=8); s.tube([p + [0, h, 0], p + [0, h * 1.12, 0]], [r * .86, r * .86], lid, n=8)


def hat(s, p, r=.24, mat='hide', band='red', rot=(0, 0, 0), curl=.10):
    """A wide hat, its brim curling at the sides."""
    with s.at(p, rot):
        s.sheet(lambda u, v: vec((u - .5) * 2 * r * 1.05, curl * (abs(u - .5) * 2) ** 2.2, (v - .5) * 2 * r * 1.35 * math.sqrt(max(.05, 1 - (abs(u - .5) * 1.7) ** 2))), 6, 4, .02, mat)
        s.tube([(0, 0, 0), (0, r * .42, 0), (0, r * .74, 0)], [r * .56, r * .50, r * .40], mat, n=8); s.belt((0, r * .12, 0), r * .56, r * .56, r * .18, .008, band, n=8)


# ------------------------------------------------------------------ to sit and lie on
@prop(F, 64, n=2)
def HideSofa(s, i):
    """A sofa of peeled logs, 2.2 m: a woven blanket thrown over, fat cushions. 1 is a chair of the same. @Cloth, Paint (cushions)."""
    mats(s, 99); w = 2.2 if i == 0 else 1.05; h = w / 2
    for q in (-1, 1):
        s.tube([(q * h, 0, .42), (q * h, .86, .42)], .085, 'pole', n=6); s.tube([(q * h, 0, -.42), (q * h, 1.18, -.52)], .085, 'pole', n=6); s.tube([(q * h, .70, .56), (q * h, .74, -.52)], .095, 'pole', n=6)
    for y, z in ((.30, .40), (.30, -.40)):
        s.tube([(-h, y, z), (h, y, z)], .08, 'pole', n=6)
    s.tube([(-h - .12, 1.10, -.52), (h + .12, 1.10, -.52)], .075, 'pole', n=6); s.tube([(-h, .74, -.48), (h, .74, -.48)], .06, 'pole', n=5)
    n = 3 if i == 0 else 1
    for k in range(n):
        x = -h + .10 + (w - .2) * (k + .5) / n; cushion(s, (x, .44, .02), (w - .24) / n, .22, .84, 'hide'); cushion(s, (x, .82, -.38), (w - .24) / n * .96, .60, .20, 'hide', rot=(-12, 0, 0))
    s.sheet(lambda u, v: vec(h * (.52 - .5 * u) * (1 if i == 0 else 1.2) - (h * .3 if i else 0), (1.24 - .72 * min(1, v * 2.2) if v < .455 else .575 - .02 * math.sin(u * 9)) if v < .82 else .575 - (v - .82) * 2.0, (-.64 + .33 * min(1, v * 2.2) if v < .455 else -.30 + (v - .455) / .365 * .76) if v < .82 else .47 + .02 * math.sin(u * 12)), 5, 11, .03, 'tcloth')
    if i == 0:
        cushion(s, (-.72, .76, -.16), .44, .42, .18, 'pad', rot=(-24, 14, 8)); cushion(s, (.78, .74, -.18), .40, .38, .18, 'pad', rot=(-24, -16, -6))


@prop(F, 64)
def RockChair(s):
    """A rocking chair with a blanket over its back. @Cloth."""
    mats(s, 99)
    for q in (-1, 1):
        s.tube(bend([(q * .30, .20, -.72), (q * .30, .05, -.30), (q * .30, .03, .15), (q * .30, .16, .62)], 6), .032, 'wood', n=4); s.tube([(q * .30, .05, .28), (q * .31, .78, .30)], .032, 'wood', n=5); s.tube([(q * .28, .05, -.28), (q * .27, .50, -.26), (q * .26, 1.42, -.50)], .034, 'wood', n=5); s.tube([(q * .32, .78, .38), (q * .30, .76, -.32)], [.045, .035], 'wood', n=5)
    s.box((0, .47, .02), (.64, .06, .62), 'wood', bevel=.02); [s.box((0, y, z), (.52, .10, .03), 'wood', rot=(-14, 0, 0)) for y, z in ((.86, -.36), (1.08, -.42), (1.32, -.48))]; cushion(s, (0, .54, .04), .56, .12, .54, 'cloth')
    s.sheet(lambda u, v: vec((u - .5) * .62, 1.48 - .74 * abs(v * 2 - .7) + .02 * math.sin(u * 14), -.53 + (.10 if v > .35 else -.03) + (v > .35) * .16 * (v - .35)), 5, 7, .025, 'tcloth')


@prop(F, 64)
def BarrelSeat(s):
    """Half a barrel, cut for an armchair, buttoned. Fabric."""
    mats(s, 99); n = 11; rows = []
    for y, r in ((0, .40), (.25, .47), (.50, .49), (.92, .46)):
        rows.append([(r * math.sin(a), y if y < .6 else (.60 + .44 * max(0, math.cos(a * .5 + 0)) ** .5 * (1 if abs(a) < 2.2 else .7)), -r * math.cos(a)) for a in np.linspace(-2.3, 2.3, n)])
    V = np.array(rows).reshape(-1, 3); s.mesh(np.concatenate([V, V * [.90, 1, .90]]), [q for a in range(3) for b in range(n - 1) for q in ((a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b)[::-1], tuple(4 * n + k for k in (a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b)))] + [(3 * n + b, 3 * n + b + 1, 7 * n + b + 1, 7 * n + b)[::-1] for b in range(n - 1)] + [(a * n + e, (a + 1) * n + e, (a + 5) * n + e, (a + 4) * n + e)[::(1 if e else -1)] for a in range(3) for e in (0, n - 1)], 'plank', orient=False)
    [s.belt((0, y, 0), r, r, .07, .015, 'iron', n=14) for y, r in ((.12, .435), (.40, .49))]; s.lathe([(.0, .30), (.42, .30), (.42, .42)], 'dark', n=12); cushion(s, (0, .48, .04), .78, .20, .78, 'cloth'); cushion(s, (0, .80, -.30), .62, .46, .16, 'cloth', rot=(-10, 0, 0))


@prop(F, 64)
def SaddleStool(s):
    """A bar stool with a saddle on it. Paint."""
    mats(s, 99); leg4(s, .26, .26, .70, .035, 'pole', .13); s.ringtube((0, .26, 0), .27, .025, 'iron', n=8, k=4, rot=(90, 0, 0))
    s.sheet(lambda u, v: vec((u - .5) * .66 * (1 if .2 < v < .8 else .82), .80 - .42 * (abs(u - .5) * 2) ** 2.4 + .10 * (abs(v - .5) * 2) ** 2, (v - .5) * .62), 6, 5, .06, 'hide'); s.blob((0, .80, 0), (.15, .06, .24), 'pad', n=7, k=4); s.tube(bend([(0, .86, .26), (0, 1.0, .30), (0, 1.02, .38)], 4), [.045, .035, .035, .05, .05], 'brass', n=5); s.tube([(-.16, .88, -.30), (0, .96, -.32), (.16, .88, -.30)], .035, 'hide', n=4)
    [s.tube([(q * .32, .46, .02), (q * .33, .30, .02)], .014, 'hide', n=3) or s.ringtube((q * .33, .24, .02), .07, .014, 'brass', n=7, k=3) for q in (-1, 1)]


@prop(F, 64, n=4)
def PlankTable(s, i):
    """A long table, 2.4 x 1: 0 bare but for a lamp and flowers, 1 laid for supper, 2 cards, coins and mugs, 3 a map held down by whatever was handy. Glow, Petal."""
    mats(s, 99); s.box((0, .80, 0), (2.4, .09, 1.0), 'plank', bevel=.02)
    for q in (-1, 1):
        s.box((q * .86, .40, .24), (.12, .86, .12), 'wood', rot=(24, 0, 0)); s.box((q * .86, .40, -.24), (.12, .86, .12), 'wood', rot=(-24, 0, 0)); s.box((q * .86, .70, 0), (.10, .10, .72), 'wood')
    s.box((0, .32, 0), (1.72, .09, .10), 'wood'); y = .85
    if i == 0:
        lantern(s, (0, y, 0), .34); s.tube([(.55, y, .1), (.55, y + .16, .1), (.55, y + .22, .1)], [.07, .10, .06], 'clay', n=7); [flower(s, (.55 + .03 * k, y + .18, .1 + .02 * (k % 2)), .20 + .04 * k, .06, k % 3) for k in (-1, 0, 1)]
    elif i == 1:
        s.lathe([(.12, y), (.24, y + .06), (.27, y + .20), (.22, y + .26)], 'iron', n=9, cap1=False); s.tube([(0, y + .20, 0), (0, y + .23, 0)], [.23, .23], 'red', n=9); [s.blob((.10 * math.cos(a), y + .25, .10 * math.sin(a)), .05, 'glow', n=5, k=3) for a in (0, 2.1, 4.2)]; s.tube([(.05, y + .20, .05), (.34, y + .46, .12)], .018, 'wood', n=4)
        for x, z in ((-.80, .24), (-.80, -.24), (.80, .24), (.80, -.24), (.38, -.30), (-.38, .30)):
            s.tube([(x, y, z), (x, y + .025, z)], [.10, .15], 'page', n=9); s.blob((x, y + .05, z), (.09, .04, .07), ('sandy', 'moss', 'red')[int(abs(x * 10 + z * 10)) % 3], n=6, k=3); s.tube([(x + .20, y, z), (x + .20, y + .13, z)], .045, 'tin', n=6)
        [s.blob((-.42 + .13 * k, y + .07, -.16 + .04 * (k % 2)), (.10, .06, .08), 'sandy', n=6, k=4) for k in range(3)]
    elif i == 2:
        r = np.random.default_rng(3)
        for k in range(12):
            s.box((r.uniform(-.9, .9), y + .008 + .004 * k, r.uniform(-.38, .38)), (.10, .006, .15), 'page' if k % 3 else 'b1', rot=(0, r.uniform(0, 180), 0))
        for x, z, n in ((-.5, .1, 5), (.42, -.12, 7), (.1, .24, 3), (-.15, -.22, 4)):
            [s.tube([(x + .008 * (k % 2), y + .02 * k, z), (x + .008 * (k % 2), y + .02 * k + .018, z)], .05, ('gold', 'red', 'gold', 'steel')[k % 4], n=8) for k in range(n)]
        for x, z in ((-.95, -.25), (.95, .2), (-.2, .38)):
            s.tube([(x, y, z), (x, y + .17, z)], .065, 'tin', n=7); s.ringtube((x + .08, y + .09, z), .045, .012, 'tin', n=6, k=3); s.blob((x, y + .17, z), (.062, .03, .062), 'page', n=6, k=3)
    else:
        s.sheet(lambda u, v: vec((u - .5) * 1.7, y + .012 + .06 * max(0, abs(u - .5) * 2 - .86) * 6, (v - .5) * .84), 8, 3, .012, 'page'); s.tube([(-.6, y + .03, .2), (-.3, y + .03, -.1), (0, y + .03, .05), (.4, y + .03, -.2), (.6, y + .03, .1)], .018, 'red', n=3, flat=(1, .4)); s.slab(star(.09), .012, 'red', c=(.62, y + .035, .12), rot=(90, 0, 0)); lantern(s, (-.7, y, -.26), .30); s.blob((.72, y + .06, -.28), (.09, .07, .08), 'rock', n=6, k=4); s.tube([(.05, y + .03, .30), (.42, y + .04, .34)], [.02, .008], 'brass', n=5); s.lathe([(.07, y), (.07, y + .03)], 'brass', n=8)


def lantern(s, p, h=.4, glow='glow'):
    """A storm lantern, its handle up."""
    with s.at(p, scale=h / .4):
        s.lathe([(.12, 0), (.13, .03), (.10, .06)], 'brassy', n=8); s.lathe([(.075, .06), (.10, .14), (.07, .25)], glow, n=7); s.lathe([(.09, .25), (.10, .28), (.05, .33), (.03, .36)], 'brassy', n=8); [s.tube([(q * .11, .04, 0), (q * .125, .16, 0), (q * .09, .27, 0)], .012, 'iron', n=3) for q in (-1, 1)]; s.ringtube((0, .36, 0), .07, .010, 'iron', n=8, k=3, arc=180)


@prop(F, 64)
def PlankBench(s):
    """A bench to go with the long table, 2.2 m."""
    mats(s, 99); s.box((0, .46, 0), (2.2, .08, .38), 'plank', bevel=.02); [s.box((q * .8, .22, 0), (.10, .46, .32), 'wood', taper=(1, .8)) for q in (-1, 1)]; s.box((0, .24, 0), (1.6, .07, .08), 'wood')


@prop(F, 64)
def WagonTable(s):
    """A cartwheel on a keg, for a table: 1.5 m across. Glow."""
    mats(s, 99); s.lathe([(.26, 0), (.32, .18), (.33, .34), (.32, .50), (.26, .68)], 'plank', n=10); [s.belt((0, y, 0), r, r, .05, .012, 'iron', n=10) for y, r in ((.12, .305), (.56, .30))]; None
    s.ringtube((0, .76, 0), .70, .05, 'wood', n=16, k=5, rot=(90, 0, 0)); s.belt((0, .76, 0), .74, .74, .07, .015, 'iron', n=16); [s.tube([(.08 * math.cos(a), .76, .08 * math.sin(a)), (.70 * math.cos(a), .76, .70 * math.sin(a))], .032, 'wood', n=4) for a in np.linspace(0, TAU, 11)[:-1]]; s.tube([(0, .70, 0), (0, .84, 0)], [.12, .10], 'iron', n=8); [s.box((0, .80, 0), (1.10, .025, .24), 'plank', rot=(0, a, 0)) for a in (20, 80, 140)]
    lantern(s, (.12, .82, .10), .30); s.tube([(-.30, .82, -.14), (-.30, .98, -.14)], .06, 'tin', n=7)


@prop(F, 64)
def Banquette(s):
    """A bench of clay growing out of the wall, 3 m, heaped with cushions. @Adobe, @Cloth, Paint, Fabric."""
    mats(s, 99); s.box((0, .22, .42), (3.0, .44, .84), 'tadobe'); s.box((0, .62, .10), (3.0, .84, .20), 'tadobe'); [s.box((q * 1.42, .44, .42), (.18, .46, .84), 'tadobe') for q in (-1, 1)]; s.box((0, .48, .46), (2.62, .10, .72), 'tcloth')
    for k, (x, r) in enumerate(((-1.02, 12), (-.48, -8), (.10, 6), (.62, -12), (1.08, 9))):
        cushion(s, (x, .78, .28), .50, .48, .18, ('pad', 'cloth', 'b3', 'pad', 'cloth')[k], rot=(-18, r, r * .6))


@prop(F, 64, n=2)
def CushionPile(s, i):
    """Big floor cushions, some to sit on and some to lean on, 2 m across. @Cloth, Paint, Fabric."""
    mats(s, 99)
    for x, y, z, w, m, r in (((0, .14, .1, 1.1, 'tcloth', (0, 12, 0)), (-.62, .14, -.36, .8, 'pad', (0, -20, 0)), (.60, .14, -.42, .84, 'cloth', (0, 30, 0)), (-.1, .42, -.62, .74, 'tcloth', (-58, 6, 0)), (.78, .13, .52, .62, 'pad', (0, 50, 0))), ((0, .15, 0, 1.24, 'cloth', (0, -16, 0)), (.1, .40, -.06, .86, 'tcloth', (3, 25, 2)), (-.86, .13, .30, .66, 'tcloth', (0, 8, 0)), (.92, .13, -.24, .64, 'pad', (0, -28, 0))))[i]:
        cushion(s, (x, y, z), w, .30, w * .92, m, rot=r)


@prop(F, 64)
def Bunks(s):
    """Two bunks of rough timber with a ladder at the foot, 2.3 m long (heads at -x). @Cloth, Paint."""
    mats(s, 99); [s.box((a * 1.12, 1.15, b * .50), (.12, 2.3, .12), 'wood') for a in (-1, 1) for b in (-1, 1)]
    for y in (.42, 1.48):
        [s.box((0, y, b * .50), (2.2, .16, .07), 'wood') for b in (-1, 1)]; [s.box((a * 1.12, y + .16, 0), (.07, .40, .94), 'plank') for a in (-1, 1)]; s.box((0, y + .10, 0), (2.12, .16, .90), 'page'); cushion(s, (-.84, y + .26, 0), .40, .18, .68, 'white'); s.sheet(lambda u, v, y=y: vec(-.55 + 1.62 * u, y + .22 + .03 * math.sin(u * 9 + v * 5) if .1 < v < .84 else y + .04, -.52 + 1.08 * v), 7, 6, .04, 'tcloth')
    [s.tube([(1.24, 0, q * .22), (1.18, 1.95, q * .22)], .032, 'pole', n=5) for q in (-1, 1)]; [s.tube([(1.23 - .01 * k, .32 + .32 * k, -.22), (1.23 - .01 * k, .32 + .32 * k, .22)], .025, 'pole', n=4) for k in range(5)]


@prop(F, 64)
def Cot(s):
    """A cot in a cell or a corner, 2 m (head at -x). @Cloth."""
    mats(s, 99); [s.box((a * .95, .30, b * .36), (.07, .60 if a < 0 else .46, .07), 'iron') for a in (-1, 1) for b in (-1, 1)]; [s.box((0, .32, b * .36), (1.9, .06, .05), 'iron') for b in (-1, 1)]; s.box((0, .40, 0), (1.86, .14, .72), 'page'); cushion(s, (-.70, .54, 0), .36, .16, .54, 'white'); s.sheet(lambda u, v: vec(-.45 + 1.36 * u, .50 + .02 * math.sin(u * 11) if .1 < v < .86 else .30, -.42 + .86 * v), 6, 6, .03, 'tcloth')


@prop(F, 64, n=3)
def WovenRug(s, i):
    """A rug: 0 a fringed one 3 x 2, 1 a round one 2.6 across, 2 a runner 5 x 1.3. @Cloth."""
    mats(s, 99)
    if i == 1:
        s.slab([(1.3 * math.cos(a), 1.3 * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]], .022, 'tcloth', c=(0, .012, 0), rot=(90, 0, 0), edge='rope'); s.ringtube((0, .018, 0), 1.29, .022, 'rope', n=18, k=3, rot=(90, 0, 0))
    else:
        w, d = ((3.0, 2.0), None, (5.0, 1.3))[i]; s.box((0, .012, 0), (w, .024, d), 'tcloth'); [s.box((q * (w / 2 + .06), .010, -d / 2 + d * (k + .5) / 9), (.12, .012, d / 22), 'rope') for q in (-1, 1) for k in range(9)]


# ------------------------------------------------------------------ light
@prop(F, 64)
def LampCrook(s):
    """A lantern hung on a crook, 3 m, for a street or a yard. Glow."""
    mats(s, 99); s.lathe([(.22, 0), (.22, .14), (.10, .22)], 'rock', n=7); s.tube(bend([(0, 0, 0), (.02, 1.4, 0), (-.03, 2.5, 0), (.10, 3.05, 0), (.45, 3.12, 0), (.60, 2.92, 0)], 10), [.075, .07, .065, .06, .06, .055, .05, .045, .04, .035, .03], 'pole', n=6); s.tube([(.60, 2.92, 0), (.60, 2.80, 0)], .012, 'iron', n=3); lantern(s, (.60, 2.28, 0), .54); s.tube([(.02, 1.8, 0), (.30, 2.6, 0)], .02, 'rope', n=3)


@prop(F, 64, n=2, ground=None)
def HangLamps(s, i):
    """Lanterns on ropes from a beam at y 0: 0 three together, 1 one big one. Glow."""
    mats(s, 99)
    for x, z, l, h in (((-.35, .1, 1.1, .46), (.28, -.18, .7, .40), (.10, .30, 1.5, .52)) if i == 0 else ((0, 0, .9, .85),)):
        s.tube([(x, 0, z), (x, -l, z)], .016, 'rope', n=3); lantern(s, (x, -l - h * .95, z), h)


@prop(F, 64, ground=None)
def PepperLights(s):
    """A string of glowing peppers, 3.2 m along x, sagging. Glow."""
    mats(s, 99); f = lambda t: vec((t - .5) * 3.2, -.42 * (1 - (2 * t - 1) ** 2), 0); s.tube([f(k / 10) for k in range(11)], .012, 'rope', n=3)
    for k in range(9):
        p = f((k + .5) / 9); a = (k * 37) % 30 - 15; s.tube([p, p + [.01, -.05, 0]], .018, 'moss', n=4); s.spike(p + [0, -.05, 0], p + [.05 * math.sin(a), -.32, .03], .05, 'spirit', n=5, curl=(.03 * (1 if k % 2 else -1), 0, 0), steps=3)


@prop(F, 64)
def PaperLights(s):
    """Paper bags with a candle in each, set down in a row of three. Glow."""
    mats(s, 99)
    for x, z, h in ((-.32, 0, .34), (.02, .08, .40), (.36, -.04, .32)):
        s.rings([[(x + a * r, y, z + b * r * .7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((0, .11), (h * .7, .12), (h, .13))], 'spirit', cap1=False); s.belt((x, h - .02, z), .15, .11, .05, .008, 'page', n=4)


# ------------------------------------------------------------------ the shops
@prop(F, 64, n=4)
def GoodsShelf(s, i):
    """Shelves on a wall, 2.3 x 2.7, loaded: 0 tins, jars and flour; 1 hats, boots and shirts; 2 rope, lamps and pans; 3 a bit of everything, and a cat. Glow, Paint, Fabric."""
    mats(s, 99); [s.box((q * 1.12, 1.35, .20), (.08, 2.7, .42), 'wood') for q in (-1, 1)]; s.box((0, 1.35, .02), (2.24, 2.7, .04), 'plank'); Y = (.10, .72, 1.34, 1.96); [s.box((0, y, .21), (2.2, .05, .40), 'wood') for y in Y]; s.box((0, 2.72, .22), (2.44, .10, .50), 'wood'); r = np.random.default_rng(i + 3)
    for a, y in enumerate(Y):
        x = -1.02
        while x < .95:
            k = (a + int(r.integers(0, 3))) % 3 if i == 3 else (0, 1, 2)[i]; w = .16 + .10 * r.random(); y0 = y + .03
            if k == 0:
                j = int(r.integers(0, 4)); 
                if j == 0:
                    for e in range(2): s.tube([(x + w * .5, y0 + .17 * e, .22), (x + w * .5, y0 + .17 * e + .15, .22)], .075, ('tin', 'red', 'b2', 'gold')[int(r.integers(0, 4))], n=8)
                elif j == 1: jar(s, (x + w * .5, y0, .22), .28, .085, ('glow', 'pad', 'b4')[int(r.integers(0, 3))])
                elif j == 2: s.box((x + w * .5, y0 + .15, .22), (.17, .30, .20), ('page', 'b0', 'b5')[int(r.integers(0, 3))], bevel=.01)
                else: bottle(s, (x + w * .5, y0, .22), .36, .055, ('glow', 'b3', 'cloth')[int(r.integers(0, 3))])
            elif k == 1:
                j = int(r.integers(0, 3)); w = .34
                if j == 0: hat(s, (x + .17, y0 + .02, .24), .19, ('hide', 'dark', 'sandy')[int(r.integers(0, 3))], ('red', 'gold', 'b2')[int(r.integers(0, 3))])
                elif j == 1: [s.tube([(x + .10 + .13 * e, y0 + .34, .18), (x + .10 + .13 * e, y0 + .10, .18), (x + .10 + .13 * e, y0 + .05, .32)], [.06, .055, .05], 'hide', n=6) for e in range(2)]
                else: [s.box((x + .16, y0 + .035 + .07 * e, .22), (.30, .06, .28), ('cloth', 'pad', 'b1', 'b5', 'page')[(e + a) % 5], bevel=.012) for e in range(4)]
            else:
                j = int(r.integers(0, 4)); w = .30
                if j == 0: [s.ringtube((x + .15, y0 + .04 + .05 * e, .22), .11, .03, 'rope', n=9, k=4, rot=(90, 0, 0)) for e in range(3)]
                elif j == 1: lantern(s, (x + .14, y0, .22), .42)
                elif j == 2: s.tube([(x + .15, y0 + .17, .06), (x + .15, y0 + .17, .14)], [.13, .16], 'iron', n=9); s.tube([(x + .15, y0 + .32, .10), (x + .15, y0 + .50, .10)], .016, 'iron', n=4)
                else: s.tube([(x + .14, y0, .22), (x + .14, y0 + .24, .22)], [.09, .12], 'tin', n=8)
            x += w + .05
    if i == 3:
        s.blob((.3, 2.16, .26), (.24, .13, .15), 'coal', n=8, k=5); s.blob((.52, 2.24, .30), (.10, .09, .09), 'coal', n=7, k=4); [s.spike((.50 + .07 * q, 2.30, .30), (.50 + .09 * q, 2.40, .30), .035, 'coal', n=4, steps=1) for q in (-1, 1)]; s.tube(bend([(.08, 2.10, .30), (-.05, 1.95, .42), (-.02, 1.78, .44)], 5), .03, 'coal', n=4)


@prop(F, 64, n=3)
def Counter(s, i):
    """A shop's counter, 3 m, the keeper behind it at -z: 0 a till, scales and candy jars; 1 a glass top with rings on velvet; 2 bare, with a bell and a ledger. Glow, Paint, Crystal."""
    mats(s, 99); s.box((0, .52, 0), (3.0, 1.04, .72), 'plank', bevel=.02); s.box((0, 1.08, .02), (3.16, .09, .90), 'wood', bevel=.02); s.box((0, .08, .02), (3.04, .16, .78), 'dark'); [s.box((x, .56, .37), (.62, .68, .03), 'wood') for x in (-1.1, -.37, .37, 1.1)]; y = 1.125
    if i == 0:
        s.box((-1.0, y + .16, -.02), (.52, .32, .46), 'brass', bevel=.03); s.box((-1.0, y + .42, -.08), (.44, .22, .10), 'brass', bevel=.03, rot=(-12, 0, 0)); [s.blob((-1.16 + .08 * a, y + .22 - .05 * b, .23 + .02 * b), .026, 'page', n=5, k=3) for a in range(5) for b in range(3)]; s.box((-.70, y + .22, 0), (.04, .05, .05), 'wood')
        [jar(s, (.05 + .30 * k, y, .05), .36, .12, ('glow', 'red', 'b4', 'gold')[k]) for k in range(4)]; s.tube([(1.28, y, 0), (1.28, y + .34, 0)], .03, 'brass', n=5); s.tube([(1.02, y + .30, 0), (1.54, y + .36, 0)], .018, 'brass', n=4); [s.tube([(x, h, 0), (x, h - .02, 0)], [.12, .09], 'brass', n=8) for x, h in ((1.02, y + .12), (1.54, y + .18))]
    elif i == 1:
        s.box((0, y + .10, .05), (2.7, .20, .62), 'b1'); [s.box((0, y + .22, .05 + q * .31), (2.8, .05, .05), 'brass') for q in (-1, 1)]; [s.box((q * 1.37, y + .12, .05), (.05, .24, .66), 'brass') for q in (-1, 1)]
        for k in range(11):
            x = -1.18 + .236 * k; z = .05 + .14 * (-1) ** k; (s.ringtube((x, y + .24, z), .05, .014, 'gold', n=8, k=3) or s.gem((x, y + .31, z), .035, .07, 'crystal', n=5)) if k % 3 else s.gem((x, y + .27, z), .06, .15, 'crystal', n=6)
    else:
        disc(s, (.9, y, .1), .09, .03, 'brass'); s.blob((.9, y + .05, .1), (.075, .06, .075), 'brass', n=7, k=4); s.blob((.9, y + .125, .1), .018, 'iron', n=5, k=3); open_book(s, (-.3, y + .01, .05), .62, .44, (0, 8, 0)); s.tube([(.15, y + .02, .1), (.32, y + .10, -.02)], [.010, .004], 'white', n=3); lantern(s, (-1.15, y, 0), .40)


@prop(F, 64)
def Sacks(s):
    """Open sacks with a scoop: beans, flour, something that glows. 1.6 m. Glow."""
    mats(s, 99)
    for x, z, r, m in ((-.52, 0, .30, 'red'), (.06, .10, .32, 'white'), (.60, -.04, .27, 'spirit')):
        s.tube([(x, 0, z), (x, .14, z), (x, .42, z), (x, .54, z)], [r * .85, r * 1.05, r, r * .84], 'sandy', n=9); s.belt((x, .56, z), r * .92, r * .92, .10, .04, 'sandy', n=9); s.blob((x, .52, z), (r * .80, .12, r * .80), m, n=8, k=4)
    s.tube([(-.52, .62, .04), (-.30, .82, .14)], .018, 'wood', n=4); s.tube([(-.60, .60, .0), (-.52, .63, .04)], [.08, .05], 'tin', n=6)


@prop(F, 64)
def PickleKeg(s):
    """The pickle barrel, its lid off, tongs in it. Glow."""
    mats(s, 99); s.lathe([(.32, 0), (.40, .24), (.42, .46), (.40, .68), (.34, .90)], 'plank', n=11, cap1=False); [s.belt((0, y, 0), r, r, .06, .015, 'iron', n=11) for y, r in ((.14, .375), (.46, .42), (.78, .375))]; s.tube([(0, .80, 0), (0, .82, 0)], [.33, .33], 'spirit', n=11); [s.tube([(.12 * math.cos(a), .80, .12 * math.sin(a)), (.18 * math.cos(a + .5), .90, .18 * math.sin(a + .5))], [.045, .035], 'moss', n=5) for a in (.4, 2.4, 4.6)]; s.tube([(.1, .82, .1), (.36, 1.18, .24)], .014, 'steel', n=3); None


@prop(F, 64)
def ClothBolts(s):
    """Bolts of cloth on a table, one run out for a look. 2 m. @Cloth, Paint, Fabric."""
    mats(s, 99); s.box((0, .74, 0), (2.0, .07, .9), 'plank'); leg4(s, 1.8, .7, .72); M = ('pad', 'cloth', 'b1', 'tcloth', 'b5', 'b3', 'page')
    for k in range(9):
        a, b = k % 5, k // 5; x = -.74 + .36 * a + .18 * b; s.tube([(x, .90 + .22 * b, -.42), (x, .90 + .22 * b, .40)], .125, M[(k * 3) % 7], n=8); s.tube([(x, .90 + .22 * b, .38), (x, .90 + .22 * b, .44)], .04, 'sandy', n=6)
    s.sheet(lambda u, v: vec(-.74 + .60 * (u - .5), (.80 if v < .45 else .80 - (v - .45) * 1.5) + .015 * math.sin(u * 14), .38 + .12 * min(1, v / .45) + .04 * math.sin(u * 9)), 5, 7, .02, 'pad')


@prop(F, 64, n=2)
def HatWall(s, i):
    """Hats on pegs, 2.4 m of them, over a rail of scarves. Paint, Fabric."""
    mats(s, 99); s.box((0, 1.0, .03), (2.4, 1.9, .05), 'plank'); [s.box((0, y, .06), (2.5, .09, .08), 'wood') for y in (.08, 1.96)]
    for k in range(8):
        x, y = -.87 + .58 * (k % 4), 1.52 - .62 * (k // 4); s.tube([(x, y, .05), (x, y + .03, .20)], .02, 'wood', n=4); hat(s, (x, y - .06, .17), .24, ('hide', 'dark', 'sandy', 'pad', 'coal', 'cloth')[(k * 5 + i) % 6], ('red', 'gold', 'b2', 'white')[(k + i) % 4], rot=(74, 0, (k * 37) % 20 - 10))
    [s.sheet(lambda u, v, x=x: vec(x + (u - .5) * .20 * (1 - .3 * v), .38 - .46 * v, .10 + .03 * math.sin(u * 6 + x)), 3, 4, .014, m) for x, m in ((-.95, 'red'), (-.55, 'tcloth'), (-.15, 'b2'), (.25, 'pad'), (.65, 'tcloth'), (1.0, 'cloth'))]


@prop(F, 64)
def SaddleRack(s):
    """A saddle fit for a parade on a trestle. Paint, Crystal."""
    mats(s, 99); [s.box((q * .22, .45, e * .40), (.08, .96, .08), 'wood', rot=(0, 0, q * 14)) for q in (-1, 1) for e in (-1, 1)]; s.box((0, .90, 0), (.14, .14, 1.1), 'wood')
    s.sheet(lambda u, v: vec((u - .5) * 1.06 * (1 if .15 < v < .85 else .86), 1.10 - .66 * (abs(u - .5) * 2) ** 2.0 + .14 * (abs(v - .5) * 2) ** 2, (v - .5) * .92), 8, 6, .07, 'hide'); s.sheet(lambda u, v: vec((u - .5) * 1.22, 1.03 - .80 * (abs(u - .5) * 2) ** 2.0, (v - .5) * 1.06), 8, 4, .03, 'tcloth'); s.blob((0, 1.13, -.02), (.20, .08, .32), 'pad', n=8, k=4)
    s.tube(bend([(0, 1.18, .40), (0, 1.36, .46), (0, 1.38, .56)], 4), [.06, .05, .045, .06, .07], 'brass', n=6); s.tube(bend([(-.26, 1.16, -.42), (0, 1.36, -.48), (.26, 1.16, -.42)], 6), .05, 'hide', n=5); [s.gem((q * .30, 1.02, .20 - .20 * k), .035, .06, 'crystal', n=5) for q in (-1, 1) for k in range(3)]; [s.tube([(q * .52, .60, .06), (q * .54, .34, .06)], .02, 'hide', n=3) or s.ringtube((q * .54, .24, .06), .11, .02, 'brass', n=8, k=3) for q in (-1, 1)]


@prop(F, 64)
def TackWall(s):
    """Lassos, bridles, horseshoes and a cartwheel on a wall, 2.4 x 1.9. Paint."""
    mats(s, 99); s.box((0, .95, .03), (2.4, 1.9, .05), 'plank'); [s.tube([(x, y, .05), (x, y + .02, .16)], .02, 'iron', n=4) for x, y in ((-.85, 1.62), (-.25, 1.70), (.35, 1.62), (.95, 1.55), (-.60, .80), (.30, .74))]
    [s.ringtube((-.85 + .02 * k, 1.36 - .02 * k, .11 + .02 * k), .27 - .01 * k, .018, 'rope', n=12, k=3) for k in range(3)]; s.ringtube((.95, 1.32, .12), .24, .02, 'rope', n=11, k=3); s.ringtube((.98, 1.28, .14), .22, .02, 'pad', n=11, k=3)
    for x, y, m in ((-.25, 1.68, 'hide'), (.35, 1.60, 'dark')):
        s.tube(bend([(x, y, .12), (x - .16, y - .30, .12), (x - .10, y - .62, .12), (x, y - .74, .13), (x + .10, y - .62, .12), (x + .16, y - .30, .12), (x, y, .12)], 12), .018, m, n=3); s.tube([(x - .15, y - .34, .13), (x + .15, y - .34, .13)], .018, m, n=3); [s.ringtube((x + q * .13, y - .56, .14), .05, .012, 'brass', n=7, k=3) for q in (-1, 1)]
    for x, y in ((-.60, .74), (-.30, .52), (.30, .70), (.62, .50), (0, .36)):
        s.ringtube((x, y, .09), .13, .028, 'steel', n=9, k=4, arc=260, rot=(0, 0, 140 + 20 * (x > 0)), sy=1.2)


@prop(F, 64, n=3)
def DressForm(s, i):
    """A tailor's dummy dressed for the trail: 0 a poncho and hat, 1 a gown, 2 a marshal's coat. @Cloth, Paint, Fabric."""
    mats(s, 99); s.lathe([(.26, 0), (.24, .05), (.05, .10), (.04, .80)], 'wood', n=8); s.lathe([(.16, .84), (.19, .96), (.14, 1.14), (.20, 1.36), (.17, 1.48), (.05, 1.54), (.045, 1.64)], 'page', n=9, sz=.72)
    if i == 0:
        s.rings([[(r * 1.15 * math.cos(a), y - .10 * abs(math.cos(2 * a)), r * .85 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]] for y, r in ((1.56, .07), (1.42, .28), (1.12, .42), (.92, .48))], 'tcloth', cap0=False, cap1=False, orient=False); s.rings([[(r * 1.13 * math.cos(a), y - .10 * abs(math.cos(2 * a)), r * .83 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]] for y, r in ((.92, .48), (1.12, .42), (1.42, .28))], 'tcloth', cap0=False, cap1=False, orient=False); hat(s, (0, 1.70, 0), .27, 'hide', 'red')
    elif i == 1:
        s.rings([[(r * (1 + .05 * math.cos(6 * a)) * math.cos(a), y, r * (1 + .05 * math.cos(6 * a)) * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]] for y, r in ((.06, .56), (.45, .44), (.90, .22), (1.10, .16), (1.36, .20), (1.44, .17))], 'cloth', cap0=False, cap1=False); s.belt((0, 1.0, 0), .19, .16, .10, .015, 'pad', n=10); [s.belt((0, y, 0), r, r, .06, .02, 'pad', n=14) for y, r in ((.12, .555), (.34, .485))]; s.blob((.16, 1.0, .10), (.12, .10, .06), 'pad', n=6, k=4)
    else:
        s.rings([[(r * math.cos(a), y, r * .75 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]] for y, r in ((.42, .36), (.80, .27), (1.10, .22), (1.38, .25), (1.48, .20))], 'dark', cap0=False); s.slab([(-.05, 0), (.05, 0), (.08, -.90), (-.08, -.90)], .02, 'red', c=(0, 1.44, .19)); s.slab(star(.07), .02, 'gold', c=(.12, 1.30, .20)); [s.tube([(q * .22, 1.42, 0), (q * .32, 1.1, .04), (q * .30, .84, .10)], [.08, .07, .06], 'dark', n=6) for q in (-1, 1)]; hat(s, (0, 1.70, 0), .28, 'coal', 'gold')


@prop(F, 64, n=2)
def WandWall(s, i):
    """The Wandsmith's stock: long boxes by the hundred, some with their lids off and something shining inside. 2.6 x 3. Glow, Paint."""
    mats(s, 99); [s.box((x, 1.5, .24), (.07, 3.0, .50), 'dark') for x in (-1.3, -.43, .43, 1.3)]; s.box((0, 1.5, .02), (2.6, 3.0, .04), 'dark'); s.box((0, 3.04, .26), (2.8, .10, .60), 'wood'); r = np.random.default_rng(7 + i)
    for k in range(7):
        y = .08 + .42 * k; s.box((0, y, .24), (2.56, .04, .48), 'dark')
        for c in range(3):
            x = -1.24 + .87 * c; e = x + .76
            while x < e - .05:
                n = int(r.integers(1, 5)); w = .13 + .05 * r.random(); m = ('b0', 'b1', 'b2', 'b3', 'b4', 'pad', 'b6')[int(r.integers(0, 7))]
                if r.random() < .10:
                    s.box((x + w / 2, y + .06, .34), (w, .08, .46), m); s.tube([(x + w / 2, y + .12, .12), (x + w / 2, y + .13, .60)], [.022, .010], 'spirit', n=5)
                else:
                    [s.box((x + w / 2, y + .06 + .085 * j, .26 + .05 * r.random()), (w, .078, .44), m) for j in range(n)]; s.box((x + w / 2, y + .02 + .042 * n, .49 + .03), (w * .5, .03, .01), 'gold')
                x += w + .012


@prop(F, 64)
def CrystalKiln(s):
    """A beehive kiln where crystals are grown like loaves, its mouth +z. @Adobe, Glow, Crystal."""
    mats(s, 99); s.lathe([(1.05, 0), (1.10, .5), (1.0, 1.1), (.72, 1.66), (.34, 2.0), (.30, 2.7)], 'tadobe', n=12); s.lathe([(.36, 2.62), (.38, 2.78), (.30, 2.84)], 'tstone', n=9); s.slab([(-.42, 0), (.42, 0), (.42, .40), (.30, .62), (0, .74), (-.30, .62), (-.42, .40)], .12, 'coal', c=(0, .34, .98)); s.slab([(-.32, 0), (.32, 0), (.32, .36), (.22, .52), (0, .60), (-.22, .52), (-.32, .36)], .10, 'spirit', c=(0, .38, 1.02))
    [s.gem((x, .44 + h * .4, 1.10), .07, h, 'crystal', n=5, rot=(0, 0, a)) for x, h, a in ((-.18, .34, 14), (0, .46, 0), (.17, .30, -12))]; s.box((0, .28, 1.18), (1.1, .10, .34), 'tstone'); [s.gem((1.05 * math.sin(a), y, 1.05 * math.cos(a)), .10, .34, 'crystal', n=5, rot=(math.degrees(0) + 40, math.degrees(a), 0)) for a, y in ((1.0, .9), (-1.1, .7), (1.7, 1.2), (-1.9, 1.3), (2.6, .6))]; s.tube([(-.6, .05, 1.3), (-.6, 1.4, .95)], .03, 'iron', n=4)


@prop(F, 64)
def WandTree(s):
    """A little tree in a pot that grows wands: you pick them when they start to hum. Leaf, Glow, Pot."""
    mats(s, 99); s.lathe([(.28, 0), (.36, .34), (.40, .38), (.34, .42)], 'clay', n=9); s.blob((0, .40, 0), (.32, .06, .32), 'dark', n=8, k=3); T = bend([(0, .38, 0), (.06, .8, .04), (-.05, 1.2, 0), (.03, 1.6, .02)], 7); s.tube(T, [.09, .08, .07, .065, .06, .05, .04, .03], 'bark', n=6)
    for k in range(7):
        a = k * 2.4; p = np.array(T[3 + k % 5]); o = vec(math.cos(a), .45, math.sin(a)); e = p + o * (.42 + .1 * (k % 3)); s.tube([p, (p + e) / 2 + [0, .06, 0], e], [.035, .025, .015], 'bark', n=4); clump(s, e, .15, 'leaf', n=6, b=4); s.tube([e + [0, -.04, 0], e + [.02, -.46, .02]], [.012, .022], 'wood', n=4); s.blob(e + [.02, -.50, .02], .035, 'spirit', n=6, k=4)


@prop(F, 64)
def WandLathe(s):
    """A treadle lathe with a wand half made in it, shavings about. 1.6 m. Glow."""
    mats(s, 99); s.box((0, .86, 0), (1.6, .10, .56), 'plank'); leg4(s, 1.4, .4, .82, .05, 'wood'); [s.box((x, 1.02, 0), (.16, .26, .20), 'iron') for x in (-.62, .56)]; s.tube([(-.52, 1.08, 0), (-.1, 1.08, 0), (.2, 1.08, 0), (.46, 1.08, 0)], [.05, .035, .025, .012], 'woodt', n=7); s.blob((-.05, 1.10, .04), .045, 'spirit', n=6, k=4); wheel(s, (-.72, .55, .0), .36, axis='x', spokes=6, w=.05); s.box((0, .14, .10), (.9, .05, .30), 'wood', rot=(8, 0, 0)); [s.ringtube((x, .93, z), .05, .010, 'sandy', n=6, k=3, rot=(80, 0, a)) for x, z, a in ((-.1, .18, 0), (.12, .12, 40), (.3, .2, 90), (0, -.16, 20))]; [s.tube([(.70, .92, -.18 + .09 * k), (.72, 1.16, -.18 + .09 * k)], [.012, .02], ('steel', 'wood')[k % 2], n=4) for k in range(4)]


@prop(F, 64)
def VaultDoor(s):
    """The strong room's door, 2.6 m of steel standing ajar, light coming round it. Back on the wall. Glow."""
    mats(s, 99); s.ringtube((0, 1.42, .06), 1.42, .20, 'iron', n=20, k=5); s.tube([(0, 1.42, -.02), (0, 1.42, .05)], [1.32, 1.32], 'spirit', n=20); [s.blob((1.42 * math.cos(a), 1.42 + 1.42 * math.sin(a), .24), .07, 'brass', n=6, k=3) for a in np.linspace(0, TAU, 13)[:-1]]
    with s.at((-1.34, 1.42, .18), (0, 38, 0)):
        s.tube([(1.34, 0, 0), (1.34, 0, .24)], [1.24, 1.30], 'steel', n=20); s.tube([(1.34, 0, .24), (1.34, 0, .32)], [.92, .92], 'iron', n=18); s.ringtube((1.34, 0, .46), .48, .045, 'brass', n=14, k=5); [s.tube([(1.34, 0, .46), (1.34 + .62 * math.cos(a), .62 * math.sin(a), .46)], .032, 'brass', n=5) for a in np.linspace(0, TAU, 6)[:-1]]; s.tube([(1.34, 0, .30), (1.34, 0, .52)], .10, 'brass', n=8); [s.tube([(1.34 + 1.12 * math.cos(a), 1.12 * math.sin(a), .12), (1.34 + 1.36 * math.cos(a), 1.36 * math.sin(a), .12)], .06, 'brass', n=6) for a in np.linspace(0, TAU, 9)[:-1]]


@prop(F, 64)
def BigScales(s):
    """The great balance: a feather on one side and a heap of gold on the other, and the feather's winning. 2.6 m. Glow."""
    mats(s, 99); s.lathe([(.55, 0), (.55, .14), (.30, .22), (.10, .40), (.07, 1.4), (.12, 1.6), (.07, 1.8), (.06, 2.4)], 'brass', n=9); s.blob((0, 2.5, 0), .13, 'brass', n=8, k=5); a, b = vec(-1.05, 2.12, 0), vec(1.05, 2.56, 0); s.tube([a, vec(0, 2.40, 0), b], [.035, .06, .035], 'brass', n=5)
    for p, y in ((a, 1.02), (b, 1.46)):
        [s.tube([p, (p[0] + .34 * math.cos(t), y, .34 * math.sin(t))], .010, 'brass', n=3) for t in (0, 2.09, 4.19)]; s.rings([s.ring((p[0], y + h, 0), r, r, 11) for h, r in ((0, .42), (-.09, .32), (-.12, .10))], 'brass', cap0=False, orient=False); s.rings([s.ring((p[0], y + h, 0), r, r, 11) for h, r in ((-.11, .10), (-.08, .31), (0, .41))], 'brass', cap1=False, orient=False)
    s.sheet(lambda u, v: vec(-1.05 + (u - .5) * .16 * math.sin(math.pi * min(1, v * 1.1)), 1.02 + .06 * math.sin(v * 3), (v - .5) * .62), 2, 7, .008, 'spirit'); s.tube([(-1.05, 1.03, -.36), (-1.05, 1.08, .32)], .008, 'white', n=3); [s.box((1.05 + .16 * ((k % 3) - 1), 1.42 + .08 * (k // 3), .05 * (k % 2)), (.20, .07, .10), 'gold', rot=(0, 20 * k, 0)) for k in range(7)]


@prop(F, 64)
def Teller(s):
    """An assayer's window: a counter with a brass grille over it, 3 m, open in the middle. Paint."""
    mats(s, 99); s.box((0, .55, 0), (3.0, 1.10, .60), 'dark', bevel=.02); s.box((0, 1.14, .04), (3.1, .08, .78), 'wood'); [s.box((x, .56, .31), (.80, .76, .03), 'pad') for x in (-1.0, 0, 1.0)]; [s.box((x, 1.90, -.05), (.10, 1.5, .10), 'wood') for x in (-1.45, -.45, .45, 1.45)]; s.box((0, 2.66, -.05), (3.1, .16, .20), 'wood')
    for x0 in (-1.40, .50):
        [s.tube([(x0 + .13 * k, 1.18, -.05), (x0 + .13 * k, 2.58, -.05)], .014, 'brass', n=4) for k in range(8)]; [s.tube([(x0, y, -.05), (x0 + .92, y, -.05)], .014, 'brass', n=4) for y in (1.6, 2.1)]
    s.ringtube((0, 2.12, -.05), .40, .025, 'brass', n=12, k=4, arc=180); [s.tube([(-.3 + .2 * k, 2.2, -.05), (-.3 + .2 * k, 2.58, -.05)], .014, 'brass', n=4) for k in range(4)]; s.slab(star(.16), .04, 'gold', c=(0, 2.80, -.02))


@prop(F, 64)
def GemCase(s):
    """A glass-topped case of stones on velvet, 1.6 m. Crystal, Glow."""
    mats(s, 99); s.box((0, .45, 0), (1.5, .08, .74), 'wood'); leg4(s, 1.3, .56, .44, .035, 'brass'); s.box((0, .60, 0), (1.5, .24, .74), 'dark'); s.box((0, .74, 0), (1.36, .05, .60), 'b1'); [s.box((0, 1.05, q * .35), (1.5, .04, .04), 'brass') for q in (-1, 1)]; [s.box((q * .73, .90, e * .35), (.04, .32, .04), 'brass') for q in (-1, 1) for e in (-1, 1)]; [s.box((q * .73, 1.05, 0), (.04, .04, .72), 'brass') for q in (-1, 1)]
    r = np.random.default_rng(5); [s.gem((-.52 + .26 * k, .86, r.uniform(-.16, .16)), .06 + .03 * r.random(), .16 + .10 * r.random(), 'crystal' if k % 2 else 'spirit', n=5 + k % 3, rot=(r.uniform(-14, 14), 0, r.uniform(-14, 14))) for k in range(5)]


@prop(F, 64)
def OreShelf(s):
    """Trays of ore and a rack of test tubes on a wall, 2 x 1.8. Crystal, Glow."""
    mats(s, 99); s.box((0, .9, .02), (2.0, 1.8, .04), 'dark'); [s.box((q * .98, .9, .18), (.06, 1.8, .36), 'wood') for q in (-1, 1)]; r = np.random.default_rng(8)
    for k in range(4):
        y = .06 + .50 * k; s.box((0, y, .18), (1.92, .05, .36), 'wood')
        for j in range(5):
            x = -.76 + .38 * j
            if k == 3:
                s.tube([(x, y + .05, .18), (x, y + .30, .18)], .03, 'glass', n=6); s.blob((x, y + .09, .18), (.028, .06, .028), 'spirit', n=5, k=3); continue
            s.box((x, y + .06, .20), (.32, .07, .28), 'plank'); [s.blob((x + r.uniform(-.08, .08), y + .13, .20 + r.uniform(-.06, .06)), (.07, .06, .06), ('rock', 'gold', 'coal', 'clay')[int(r.integers(0, 4))], n=5, k=3) for _ in range(3)]; (j + k) % 3 == 0 and s.gem((x, y + .20, .20), .05, .16, 'crystal', n=5)


@prop(F, 64)
def Safe(s):
    """An iron safe on lion's feet, its door open: gold, papers, half a sandwich. 1.1 m. Paint."""
    mats(s, 99); None; [s.box(c, z, 'coal', bevel=.02) for c, z in (((0, 1.14, 0), (.96, .08, .76)), ((0, .16, 0), (.96, .08, .76)), ((-.45, .65, 0), (.08, .98, .76)), ((.45, .65, 0), (.08, .98, .76)), ((0, .65, -.35), (.9, .98, .06)))]; [s.blob((a * .38, .06, b * .28), (.09, .08, .11), 'brass', n=6, k=4) for a in (-1, 1) for b in (-1, 1)]; s.box((0, .62, 0), (.82, .04, .66), 'iron')
    with s.at((-.46, .65, .38), (0, 118, 0)):
        s.box((-.44 + .88, 0, 0), (.88, .96, .10), 'coal', bevel=.02); s.box((.44, 0, .06), (.70, .78, .03), 'pad'); s.ringtube((.62, 0, .13), .12, .02, 'brass', n=9, k=3); [s.tube([(.62, 0, .13), (.62 + .17 * math.cos(a), .17 * math.sin(a), .13)], .016, 'brass', n=4) for a in (0, 2.09, 4.19)]
    [s.box((-.2 + .20 * (k % 3), .24 + .08 * (k // 3), .05), (.18, .07, .32), 'gold', bevel=.01) for k in range(6)]; [s.box((.1, .67 + .03 * k, .02), (.40, .025, .30), 'page', rot=(0, 9 * k, 0)) for k in range(4)]; s.box((-.26, .69, .1), (.16, .08, .14), 'sandy')


@prop(F, 64)
def MarshalDesk(s):
    """The marshal's desk, 2 m, seen from the front (she sits at -z): a hat, a ledger, boots' worth of wear. Glow."""
    mats(s, 99); s.box((0, .82, 0), (2.0, .08, .94), 'plank', bevel=.02); [s.box((q * .72, .40, 0), (.50, .80, .82), 'wood', bevel=.02) for q in (-1, 1)]; s.box((0, .52, .38), (1.0, .56, .04), 'wood'); s.slab(star(.24), .05, 'gold', c=(0, .54, .43)); y = .865; hat(s, (.62, y + .02, .10), .24, 'hide', 'gold', rot=(0, 30, 0)); open_book(s, (-.1, y + .01, -.10), .56, .40, (0, 180, 0)); lantern(s, (-.74, y, .16), .40); [s.box((.12 + .02 * k, y + .012 + .012 * k, .28), (.30, .010, .22), 'page', rot=(0, 14 * k - 20, 0)) for k in range(4)]; s.ringtube((.30, y + .02, -.25), .07, .014, 'steel', n=8, k=3, rot=(90, 0, 0)); s.ringtube((.46, y + .02, -.25), .07, .014, 'steel', n=8, k=3, rot=(90, 0, 0))


@prop(F, 64, n=2)
def WantedWall(s, i):
    """Posters three deep, 3 x 1.8: faces of all sorts, every one a beast. Paint."""
    mats(s, 99); s.box((0, .9, .03), (3.0, 1.8, .06), 'plank'); [s.box((0, y, .06), (3.12, .10, .10), 'wood') for y in (0, 1.8)]; r = np.random.default_rng(11 + i); up = []
    for k in range(13):
        x, y, a = r.uniform(-1.22, 1.22), r.uniform(.42, 1.42), r.uniform(-9, 9); l = 1 + max([q[2] for q in up if abs(q[0] - x) < .54 and abs(q[1] - y) < .68] or [-1]); up.append((x, y, l))          # (pinned over whichever it covers)
        with s.at((x, y, .075 + .034 * l), (0, 0, a)):
            s.box((0, 0, 0), (.46, .60, .006), 'page'); s.box((0, .23, .005), (.36, .06, .004), 'dark'); s.box((0, -.22, .005), (.30, .05, .004), 'red'); m = ('clay', 'moss', 'sandy', 'coal', 'rustm')[k % 5]; s.blob((0, .02, .008), (.12, .13, .012), m, n=8, k=3); j = k % 4
            [s.slab(o, .01, m, c=(q * .08, .14, .008)) for q in (-1, 1) for o in ([[(-.04, 0), (.04, 0), (q * .05, .10)], [(-.03, 0), (.03, 0), (.04, .16), (0, .20), (-.04, .16)], [(-.04, -.02), (.04, -.02), (q * .10, .03)], [(-.02, 0), (.02, 0), (q * .06, .14)]][j],)]; [s.blob((q * .045, .04, .018), .016, 'night', n=5, k=3) for q in (-1, 1)]; s.box((0, -.02, .016), (.16, .035, .006), 'night') if j == 1 else None
    s.slab(star(.16), .03, 'gold', c=(0, 1.96, .06))


@prop(F, 64)
def CellBars(s):
    """The front of a cell, 4.4 x 3, its door standing open (its middle at x 1.2, 1.3 wide). Nobody's been in it long."""
    mats(s, 99); [s.box((0, y, 0), (4.4, .10, .10), 'iron') for y in (.06, 2.94)]; X = [x for x in np.arange(-2.15, 2.2, .165) if not .55 < x < 1.85]; [s.tube([(x, 0, 0), (x, 2.95, 0)], .024, 'steel', n=4) for x in X]; [s.box(((a + b) / 2, 1.05, 0), (b - a, .08, .07), 'iron') for a, b in ((-2.2, .55), (1.85, 2.2))]
    [s.box((x, 1.5, 0), (.10, 3.0, .10), 'iron') for x in (-2.18, .55, 1.85, 2.18)]; s.box((1.2, 2.30, 0), (1.3, .08, .08), 'iron'); [s.tube([(.60 + .165 * k, 2.3, 0), (.60 + .165 * k, 2.94, 0)], .024, 'steel', n=4) for k in range(1, 8)]
    with s.at((.60, 0, .02), (0, -72, 0)):
        [s.box((.62, y, 0), (1.22, .08, .07), 'iron') for y in (.10, 1.05, 2.18)]; [s.box((x, 1.14, 0), (.08, 2.16, .07), 'iron') for x in (.04, 1.20)]; [s.tube([(.04 + .165 * k, .1, 0), (.04 + .165 * k, 2.18, 0)], .022, 'steel', n=4) for k in range(1, 7)]; s.box((1.08, 1.18, 0), (.20, .26, .10), 'brass')


# ------------------------------------------------------------------ the Looking Glass
@prop(F, 64)
def BarberChair(s):
    """A barber's chair: brass, buttoned leather, a lever nobody should touch. Paint."""
    mats(s, 99); s.lathe([(.36, 0), (.34, .08), (.12, .14), (.10, .44)], 'brass', n=10); cushion(s, (0, .54, .02), .66, .18, .64, 'pad'); cushion(s, (0, .98, -.34), .60, .78, .16, 'pad', rot=(-10, 0, 0)); cushion(s, (0, 1.48, -.44), .34, .22, .14, 'pad'); s.tube([(0, 1.30, -.40), (0, 1.42, -.44)], .03, 'brass', n=5)
    for q in (-1, 1):
        s.tube([(q * .38, .58, .28), (q * .40, .80, .30), (q * .40, .82, -.24)], .03, 'brass', n=5); s.box((q * .40, .84, .04), (.10, .05, .46), 'wood', bevel=.02); s.box((q * .36, .56, 0), (.06, .22, .62), 'brass', bevel=.02)
    s.box((0, .26, .50), (.44, .05, .26), 'brass', rot=(-16, 0, 0)); s.tube([(0, .46, .30), (0, .28, .46)], .035, 'brass', n=5); s.tube([(.30, .24, -.1), (.52, .50, -.24)], .02, 'brass', n=4); s.blob((.52, .52, -.24), .04, 'red', n=6, k=4)


@prop(F, 64)
def BarberShelf(s):
    """What's under the glass: a marble shelf of tonics, combs in blue, a shaving mug. 2 m, top at y .92. Glow, Paint."""
    mats(s, 99); s.box((0, .88, .22), (2.0, .08, .44), 'white', bevel=.02); s.box((0, .46, .19), (1.9, .78, .36), 'pad', bevel=.02); [s.box((x, .46, .38), (.44, .60, .03), 'wood') for x in (-.7, -.23, .23, .7)]; [bottle(s, (-.86 + .15 * k, .92, .12 + .04 * (k % 2)), .26 + .06 * (k % 3), .05, ('glow', 'red', 'b3', 'gold', 'b2')[k % 5]) for k in range(6)]; jar(s, (.30, .92, .2), .24, .07, 'b2', 'steel'); [s.tube([(.28 + .02 * k, 1.0, .2), (.26 + .04 * k, 1.28, .19)], .010, 'dark', n=3) for k in range(3)]; s.tube([(.62, .92, .22), (.62, 1.04, .22)], .06, 'page', n=8); s.blob((.62, 1.06, .22), (.055, .04, .055), 'white', n=6, k=4); s.tube([(.64, 1.05, .22), (.74, 1.22, .20)], [.012, .02], 'wood', n=4); s.blob((.86, .97, .2), (.08, .05, .06), 'cloth', n=6, k=4)


@prop(F, 64, ground=None)
def BarberPole(s):
    """A barber's pole on its bracket, turning by itself (its middle at the origin, 1.6 high). Glow."""
    mats(s, 99); n = 26
    for q, m in ((0, 'red'), (math.pi * 2 / 3, 'white'), (math.pi * 4 / 3, 'b2')):
        P = [(.10 * math.cos(q + k * .52), -.52 + 1.04 * k / n, .10 * math.sin(q + k * .52)) for k in range(n + 1)]; s.tube(P, .062, m, n=4)
    s.tube([(0, -.55, 0), (0, .55, 0)], .10, 'white', n=9); [s.lathe([(.13, y - .05), (.17, y), (.13, y + .05)], 'brass', n=9) for y in (-.58, .58)]; s.blob((0, .74, 0), .13, 'spirit', n=8, k=5); s.blob((0, -.70, 0), .08, 'brass', n=7, k=4)


@prop(F, 64)
def OldCamera(s):
    """A plate camera on its tripod, cloth over the back, looking +z. Fabric."""
    mats(s, 99); [s.tube([(0, 1.24, 0), (.52 * math.sin(a), 0, .52 * math.cos(a))], .03, 'wood', n=5) for a in (.5, 2.6, 4.7)]; s.box((0, 1.30, 0), (.34, .06, .52), 'wood'); s.box((0, 1.52, -.10), (.42, .42, .22), 'wood', bevel=.02); [s.box((0, 1.52, .06 + .05 * k), (.34 - .03 * (k % 2), .34 - .03 * (k % 2), .05), 'dark') for k in range(4)]; s.box((0, 1.52, .28), (.28, .28, .05), 'wood'); s.tube([(0, 1.52, .30), (0, 1.52, .44)], [.09, .11], 'brass', n=10); s.tube([(0, 1.52, .43), (0, 1.52, .445)], .085, 'night', n=10); s.sheet(lambda u, v: vec((u - .5) * .60, (1.78 - .02 * abs(u - .5)) if v < .35 else 1.78 - (v - .35) * 1.25, .06 - .42 * min(1, v / .35) - .08 * max(0, v - .35)), 5, 7, .02, 'cloth'); s.tube([(.20, 1.40, .1), (.42, 1.1, .2), (.36, .9, .3)], .012, 'dark', n=3); s.blob((.36, .86, .3), .05, 'red', n=6, k=4)


@prop(F, 64, n=3)
def Backdrop(s, i):
    """A painted cloth on a roller to have your picture taken in front of, 4 x 3: 0 the desert by moonlight, 1 a ship at sea, 2 riding the moon. Its back on the wall."""
    mats(s, 99); s.tube([(-2.2, 3.05, .10), (2.2, 3.05, .10)], .07, 'wood', n=6); [s.blob((q * 2.24, 3.05, .10), .10, 'gold', n=6, k=4) for q in (-1, 1)]; s.sheet(lambda u, v: vec((u - .5) * 4.0, 3.02 - 3.0 * min(1, v / .92), .10 + (max(0, v - .92) * 9)), 6, 8, .02, ('duskb', 'skyb', 'duskb')[i]); z = .125
    disc_ = lambda x, y, r, m, k=0, n=16: s.slab([(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]], .008, m, c=(x, y, z + .006 * k))
    if i == 0:
        disc_(1.1, 2.3, .42, 'wax'); [disc_(x, y, .035, 'white', 0, 5) for x, y in ((-1.6, 2.7), (-.9, 2.4), (-.2, 2.75), (.4, 2.5), (-1.3, 1.9), (1.75, 2.75), (.1, 2.05))]; s.slab([(-1.98, .08), (1.98, .08), (1.98, 1.0), (1.3, .92), (.6, 1.10), (-.2, .86), (-1.0, 1.06), (-1.98, .88)], .010, 'clay', c=(0, 0, z + .012)); s.slab([(-1.9, 1.0), (-1.8, 1.72), (-1.2, 1.76), (-1.05, 1.0)], .010, 'rustm', c=(0, 0, z + .008)); s.slab([(.5, 1.0), (.62, 1.46), (1.0, 1.5), (1.1, 1.0)], .010, 'rustm', c=(0, 0, z + .008))
        for x, h in ((-.45, 1.0), (1.55, .8)):
            s.slab([(-.08, 0), (.08, 0), (.08, h * .5), (.24, h * .5), (.24, h * .9), (.34, h * .9), (.34, h * .38), (.08, h * .38), (.08, h), (-.08, h), (-.08, h * .3), (-.32, h * .3), (-.32, h * .75), (-.22, h * .75), (-.22, h * .42), (-.08, h * .42)], .010, 'moss', c=(x, .7, z + .02))
    elif i == 1:
        disc_(-1.2, 2.3, .34, 'gold'); s.slab([(-1.98, .08), (1.98, .08)] + [(1.98 - .33 * k, .9 + .14 * (k % 2)) for k in range(13)], .010, 'seab', c=(0, 0, z + .012)); s.slab([(-.9, .95), (.8, .95), (1.15, 1.42), (-1.1, 1.36)], .012, 'wood', c=(.3, 0, z + .02), rot=(0, 0, 3)); [s.slab([(0, 0), (0, h), (w, h * .3)], .012, 'page', c=(x, 1.42, z + .02)) for x, h, w in ((.25, 1.3, .8), (.15, 1.1, -.7), (.95, .8, .4))]; s.slab([(-1.98, .08), (1.98, .08)] + [(1.98 - .33 * k, .55 + .14 * ((k + 1) % 2)) for k in range(13)], .010, 'steel', c=(0, 0, z + .03))
    else:
        s.slab(crescent(1.15), .06, 'gold', c=(0, 1.5, z + .02), rot=(0, 0, -70)); [s.slab(star(r), .02, 'gold', c=(x, y, z)) for x, y, r in ((-1.5, 2.6, .16), (1.4, 2.4, .22), (1.7, 1.3, .13), (-1.7, 1.2, .14), (.3, 2.75, .10), (-.9, 2.2, .09))]


@prop(F, 64, n=2)
def CutOut(s, i):
    """A painted board with holes for faces, 2.4 x 2.2: 0 a strong lizard lifting a small one, 1 a cactus proposing to a balloon. Paint."""
    mats(s, 99); from land import panel, reveal, hole
    h = [[(x + .19 * math.cos(a), y + .23 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]] for x, y in (((-.45, 1.50), (.62, 1.86)) if i == 0 else ((-.55, 1.62), (.55, 1.52)))]; O = [(-1.2, .05), (1.2, .05), (1.2, 2.05), (.9, 2.3), (.3, 2.2), (-.2, 2.05), (-.7, 2.15), (-1.2, 1.85)]
    panel(s, O, h, lambda u, v: (u, v, .04), 'skyb', (0, 0)); panel(s, O, h, lambda u, v: (u, v, -.02), 'plank', (0, 0), flip=True); [reveal(s, q, lambda u, v, w: (u, v, .04 - w), .06, 'plank') for q in h]; z = .055
    if i == 0:
        s.slab([(-.80, .1), (-.30, .1), (-.34, .9), (-.02, 1.05), (-.20, 1.28), (-.70, 1.28), (-.95, 1.0), (-.80, .85)], .02, 'red', c=(0, 0, z)); s.slab([(-.25, 1.0), (.40, 1.45), (.46, 1.34), (-.20, .88)], .02, 'moss', c=(0, 0, z + .01)); s.slab([(-1.0, 1.05), (-1.1, 1.9), (-.98, 1.92), (-.86, 1.05)], .02, 'moss', c=(0, 0, z + .01)); s.slab([(.36, 1.42), (.88, 1.42), (.80, 1.62), (.44, 1.62)], .02, 'b4', c=(0, 0, z + .02)); s.slab([(-.62, .1), (-.18, .1), (-.18, .28), (-.62, .28)], .02, 'dark', c=(0, 0, z + .01)); [s.slab([(0, 0), (.16, 0), (.08, .12)], .02, 'gold', c=(-.8 + .2 * k, .34, z + .02)) for k in range(3)]
    else:
        s.slab([(-.80, .1), (-.30, .1), (-.28, 1.38), (-.82, 1.38)], .02, 'moss', c=(0, 0, z)); s.slab([(-.32, .7), (.10, .8), (.10, 1.05), (-.02, 1.05), (-.04, .92), (-.32, .86)], .02, 'moss', c=(0, 0, z)); s.slab([(.55 + .42 * math.cos(a), .95 + .30 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], .02, 'pad', c=(0, 0, z)); s.tube([(.55, .65, z), (.60, .4, z), (.50, .1, z)], .012, 'rope', n=3); s.ringtube((.12, 1.16, z + .02), .06, .014, 'gold', n=8, k=3)
    [s.box((q * .8, .30, -.30), (.06, .9, .06), 'wood', rot=(38, 0, 0)) for q in (-1, 1)]


@prop(F, 64)
def DarkTable(s):
    """The dark room's bench: trays, a red lamp, pictures drying on a line that move when you're not looking. 2.2 m. Glow."""
    mats(s, 99); s.box((0, .84, .36), (2.2, .07, .72), 'wood'); [s.box((a * 1.0, .40, .36 + b * .28), (.07, .82, .07), 'wood') for a in (-1, 1) for b in (-1, 1)]; [s.box((x, .92, .38), (.52, .08, .42), m) for x, m in ((-.72, 'page'), (-.10, 'red'), (.52, 'page'))]; [s.box((x, .965, .38), (.44, .01, .34), 'spirit') for x in (-.72, .52)]; lantern(s, (.98, .88, .3), .38); s.tube([(-1.1, 1.92, .2), (0, 1.84, .2), (1.1, 1.92, .2)], .008, 'rope', n=3)
    for k in range(7):
        x = -.95 + .31 * k; s.box((x, 1.66, .2), (.22, .28, .008), 'page', rot=(0, 0, 4 * (-1) ** k)); s.box((x, 1.67, .206), (.17, .20, .006), ('dark', 'clay', 'b2', 'moss')[k % 4], rot=(0, 0, 4 * (-1) ** k)); s.blob((x, 1.66, .212), (.05, .07, .006), ('sandy', 'white', 'gold')[k % 3], n=6, k=3)
    [bottle(s, (-.98 + .16 * k, .88, .14), .30, .055, ('dark', 'red', 'b3')[k % 3]) for k in range(4)]


# ------------------------------------------------------------------ the barn
@prop(F, 64)
def StallGate(s):
    """A stall's half door and its post, 2.6 m, a feed bag on it. Paint."""
    mats(s, 99); [s.box((x, 1.05, 0), (.16, 2.1, .16), 'wood') for x in (-1.3, 1.3)]; s.box((0, .66, 0), (2.4, 1.1, .07), 'plank'); [s.box((0, y, .05), (2.4, .12, .05), 'pad') for y in (.20, 1.12)]; s.box((0, .66, .05), (2.5, .11, .05), 'pad', rot=(0, 0, 21)); s.box((0, 1.24, 0), (2.5, .08, .16), 'wood'); s.tube([(.85, 1.28, .1), (.85, .95, .14)], [.02, .17], 'sandy', n=8); s.slab(star(.16), .03, 'gold', c=(-1.3, 1.9, .10))


@prop(F, 64, n=2)
def HayMound(s, i):
    """A heap of hay to fall into, 3 m (0) or 2 m (1), a pitchfork in it."""
    mats(s, 99); k = 1.0 if i == 0 else .66; s.blob((0, .20 * k, 0), (1.5 * k, .95 * k, 1.3 * k), 'hay', n=13, k=7, shape=lambda p: p * (1 + .16 * math.sin(p[0] * 7 + 1) * math.cos(p[2] * 8) + .06 * math.sin(p[1] * 15)))
    r = np.random.default_rng(3 + i)
    for _ in range(54):
        a, e = r.uniform(0, TAU), r.uniform(.0, 1.35); p = vec(1.48 * k * math.cos(a) * math.cos(e), .20 * k + .95 * k * math.sin(e), 1.28 * k * math.sin(a) * math.cos(e)); o = r.uniform(-.34, .34, 3); s.tube([p, p + o + [0, .16, 0]], [.022, .006], 'hay', n=3)
    for _ in range(9):                          # and what's come off it
        a = r.uniform(0, TAU); q = r.uniform(1.4, 1.9) * k; s.tube([(q * math.cos(a), .02, q * math.sin(a)), (q * math.cos(a) + r.uniform(-.3, .3), .04, q * math.sin(a) + r.uniform(-.3, .3))], .014, 'hay', n=3)
    s.tube([(.3 * k, .7 * k, .1), (.75 * k, 2.0 * k, -.2)], .022, 'pole', n=4); s.tube([(.70 * k, 2.0 * k, -.2), (.80 * k, 2.02 * k, -.2)], .03, 'pole', n=4)


@prop(F, 64)
def Bronco(s):
    """A barrel on ropes and springs, saddled, that wants you off. Its saddle's at y 1.35, facing +z. Paint."""
    mats(s, 99); s.tube([(0, 1.05, -.72), (0, 1.05, -.5), (0, 1.05, 0), (0, 1.05, .5), (0, 1.05, .72)], [.30, .38, .42, .38, .30], 'plank', n=11); [s.belt((0, 1.05, z), r, r, .07, .016, 'iron', n=11, tilt=(90, 0, 0)) for z, r in ((-.45, .385), (.45, .385))]; s.sheet(lambda u, v: vec((u - .5) * .98, 1.50 - .40 * (abs(u - .5) * 2) ** 2.0 + .10 * (abs(v - .5) * 2) ** 2, (v - .5) * .70), 7, 5, .06, 'hide'); s.blob((0, 1.52, -.02), (.17, .06, .25), 'pad', n=7, k=4); s.tube([(0, 1.56, .30), (0, 1.72, .36)], [.045, .055], 'brass', n=5)
    for q in (-1, 1):                           # its head and tail are somebody's idea of a joke
        s.blob((q * .10, 1.36, .86), .07, 'white', n=6, k=4); s.blob((q * .11, 1.36, .925), .03, 'night', n=5, k=3); s.spike((q * .16, 1.42, .74), (q * .42, 1.74, .80), .06, 'bone', n=5, curl=(0, .10, 0), steps=3)
    s.tube(bend([(0, 1.1, -.74), (.05, 1.3, -.95), (-.05, .9, -1.1)], 5), [.03, .03, .035, .05, .06, .02], 'rope', n=4); s.lathe([(.60, 0), (.60, .10), (.30, .18)], 'iron', n=10); [s.ringtube((0, .20 + .10 * k, 0), .16, .025, 'steel', n=9, k=4, rot=(86, 0, 0)) for k in range(5)]; [s.tube([(.3 * a, 1.0, .5 * b), (1.5 * a, .1, 1.5 * b)], .022, 'rope', n=3) or s.box((1.5 * a, .12, 1.5 * b), (.14, .30, .14), 'wood') for a in (-1, 1) for b in (-1, 1)]


# ------------------------------------------------------------------ the Sidewinder
@prop(F, 64)
def Billiards(s):
    """A billiard table, 2.8 x 1.6, a game half played; the balls glow. Fabric (its cloth), Glow."""
    mats(s, 99); s.box((0, .62, 0), (2.7, .34, 1.5), 'darkt', bevel=.03); s.box((0, .80, 0), (2.44, .05, 1.24), 'cloth'); [s.box((0, .84, q * .72), (2.86, .12, .18), 'wood', bevel=.02) for q in (-1, 1)]; [s.box((q * 1.34, .84, 0), (.18, .12, 1.26), 'wood', bevel=.02) for q in (-1, 1)]; [s.tube([(a * 1.1, .50, b * .52), (a * 1.1, .30, b * .52), (a * 1.1, 0, b * .52)], [.12, .08, .10], 'darkt', n=7) for a in (-1, 1) for b in (-1, 1)]; [s.tube([(a, .845, b * .62), (a, .905, b * .62)], .07, 'night', n=8) for a in (-1.24, 0, 1.24) for b in (-1, 1)]
    r = np.random.default_rng(2); [s.blob((x, .865, z), .042, ('spirit', 'red', 'gold', 'white', 'b2', 'b4')[k % 6], n=7, k=5) for k, (x, z) in enumerate(((-.6, .1), (.3, -.2), (.42, -.12), (.5, .22), (.15, .35), (-.2, -.36), (.8, .02), (-.9, -.2)))]; s.tube([(-1.5, 1.0, .5), (-.66, .87, .12)], [.018, .010], 'woodt', n=4)


@prop(F, 64)
def TargetRange(s):
    """A shooting gallery, 4 x 2.6: tin birds, tin fish and a tin moon going round by themselves. Glow, Paint, Fabric."""
    mats(s, 99); s.box((0, 1.3, .06), (4.0, 2.6, .10), 'night'); [s.box((q * 1.95, 1.3, .45), (.14, 2.6, .90), 'pad') for q in (-1, 1)]; s.box((0, 2.62, .45), (4.1, .16, .96), 'pad'); s.box((0, .55, .82), (4.0, 1.1, .16), 'pad', bevel=.02); s.box((0, 1.12, .84), (4.1, .07, .36), 'wood')
    for k, y in enumerate((1.36, 1.76, 2.16)):
        s.box((0, y - .12, .30 - .07 * k), (3.7, .10, .05), 'b2' if k % 2 else 'moss')
        for j in range(6):
            x = -1.55 + .62 * j + .2 * (k % 2); z = .33 - .07 * k
            if k == 0: s.slab([(-.16, -.06), (.08, -.06), (.20, .08), (.12, .08), (.10, .18), (.0, .18), (-.02, .06), (-.18, .10)], .03, 'gold', c=(x, y + .06, z)); s.blob((x + .05, y + .19, z + .02), .015, 'night', n=4, k=3)
            elif k == 1: s.slab([(-.17, 0), (-.05, .10), (.10, .05), (.20, .12), (.20, -.12), (.10, -.05), (-.05, -.10)], .03, 'red', c=(x, y + .08, z)); s.blob((x - .08, y + .10, z + .02), .015, 'white', n=4, k=3)
            else: s.slab(star(.14), .03, 'spirit', c=(x, y + .10, z))
    s.tube([(1.2, 2.28, .20), (1.2, 2.28, .24)], .18, 'page', n=12); m = 14; [s.slab([(-.14, 0), (.14, 0), (.14, -.16), (0, -.28), (-.14, -.16)], .02, ('cloth', 'white')[k % 2], c=(-1.85 + 3.7 * k / (m - 1), 2.56, .94)) for k in range(m)]; [s.blob((x, 2.62, .96), .05, 'glow', n=6, k=4) for x in np.linspace(-1.8, 1.8, 11)]
    for x in (-1.1, .2, 1.3):                   # wands on strings to shoot with
        s.tube([(x, 1.18, .80), (x + .40, 1.24, .74)], [.03, .015], 'brass', n=5); s.blob((x + .42, 1.245, .74), .03, 'spirit', n=5, k=3)


@prop(F, 64)
def Fortune(s):
    """A clockwork tortoise in a glass box who tells fortunes for a button. 2.3 m. Glow, Fabric, Paint."""
    mats(s, 99); s.box((0, .50, 0), (1.0, 1.0, .86), 'pad', bevel=.03); [s.box((a * .46, 1.55, b * .39), (.07, 1.1, .07), 'gold') for a in (-1, 1) for b in (-1, 1)]; s.box((0, 2.14, 0), (1.10, .14, .96), 'pad', bevel=.02); s.slab([(-.5, 0), (.5, 0), (.36, .22), (0, .34), (-.36, .22)], .10, 'gold', c=(0, 2.22, .42)); s.box((0, 1.02, 0), (.94, .05, .80), 'cloth'); s.box((0, 1.55, -.40), (.90, 1.1, .03), 'cloth')
    s.blob((0, 1.30, -.12), (.26, .26, .20), 'moss', n=8, k=5); s.blob((0, 1.66, -.02), (.15, .16, .15), 'moss', n=8, k=5); [s.blob((q * .055, 1.70, .12), .025, 'spirit', n=5, k=3) for q in (-1, 1)]; hat(s, (0, 1.78, -.04), .20, 'b3', 'gold'); [s.tube([(q * .22, 1.34, 0), (q * .28, 1.16, .16), (q * .12, 1.10, .26)], [.06, .05, .05], 'moss', n=6) for q in (-1, 1)]; s.blob((0, 1.17, .24), .11, 'spirit', n=9, k=6); [s.box((-.26 + .13 * k, 1.05, .30), (.08, .01, .12), 'page', rot=(0, 10 * k - 20, 0)) for k in range(5)]; s.box((.22, .80, .45), (.12, .12, .04), 'brass'); s.blob((.22, .80, .48), .035, 'red', n=6, k=4); s.box((-.2, .60, .44), (.30, .06, .03), 'night')


@prop(F, 64)
def HornBox(s):
    """A music box as big as a wardrobe with a brass horn on it. Glow, Paint."""
    mats(s, 99); s.box((0, .62, 0), (.98, 1.24, .60), 'pad', bevel=.04); s.box((0, .80, .31), (.74, .62, .03), 'night'); [s.tube([(-.28 + .14 * k, .56, .33), (-.28 + .14 * k, 1.04 - .05 * abs(k - 2), .33)], .035, 'glow', n=5) for k in range(5)]; s.box((0, .26, .31), (.74, .26, .03), 'gold'); s.box((0, 1.27, 0), (1.06, .07, .68), 'wood'); s.tube([(0, 1.30, -.05), (0, 1.36, -.05)], .30, 'night', n=14); P = bend([(.24, 1.38, -.1), (.34, 1.7, -.18), (.1, 1.98, -.12), (-.15, 2.05, .25)], 7); s.tube(P, [.03, .035, .05, .07, .10, .17, .28, .42], 'brass', n=10); s.blob(P[-1], (.36, .36, .08), 'dark', n=9, k=3, rot=(-10, -30, 0))


@prop(F, 64)
def PrizeWall(s):
    """Prizes on a wall, 2.6 x 2: toy beasts, tin trumpets, a balloon that won't stay put. Glow, Paint, Fabric."""
    mats(s, 99); s.box((0, 1.0, .03), (2.6, 2.0, .05), 'cloth'); [s.box((0, y, .16), (2.6, .05, .30), 'wood') for y in (.05, .70, 1.35)]; s.box((0, 2.02, .16), (2.7, .10, .36), 'pad'); r = np.random.default_rng(4)
    for k in range(12):
        x, y = -1.05 + .70 * (k % 4), .08 + .65 * (k // 4); m = ('sandy', 'pad', 'moss', 'red', 'b2', 'gold')[(k * 5) % 6]; j = k % 3
        if j < 2:
            s.blob((x, y + .15, .18), (.13, .15, .11), m, n=7, k=4); s.blob((x, y + .36, .20), (.11, .10, .10), m, n=7, k=4); [s.blob((x + q * .08, y + .46, .19), (.04, .08 if j else .045, .03), m, n=5, k=3) for q in (-1, 1)]; [s.blob((x + q * .04, y + .38, .295), .016, 'night', n=4, k=3) for q in (-1, 1)]; s.blob((x, y + .33, .30), (.03, .02, .02), 'dark', n=4, k=3)
        else:
            s.tube([(x - .16, y + .10, .16), (x + .10, y + .18, .20), (x + .18, y + .21, .22)], [.02, .03, .09], 'gold', n=7); s.slab(star(.12), .03, 'spirit', c=(x - .1, y + .36, .14))
    s.blob((1.42, 2.3, .3), (.20, .25, .20), 'pad', n=8, k=5); s.tube([(1.42, 2.05, .3), (1.36, 1.5, .3)], .006, 'rope', n=3)


# ------------------------------------------------------------------ the Bone Room
@prop(F, 128, ground=None)
def GreatBones(s):
    """What they found: a winged river wyrm, 17 m from jaw to tail, lying as it lay down. Along x, head at +x; its belly's on y 0, its back at 3. Ribs to walk under. Glow: something in its skull's still awake."""
    mats(s, 99); P = bend([(-8.6, .25, 1.6), (-7.0, .35, .4), (-5.0, 1.1, -.5), (-2.5, 2.3, -.2), (0, 2.7, .1), (2.4, 2.4, .2), (4.4, 1.9, -.2), (6.0, 2.0, -.1), (7.0, 1.7, .5)], 40); P = [np.array(p) for p in P]; n = len(P)
    for k in range(n - 1):                      # vertebrae
        t = k / n; r = .10 + .20 * math.sin(math.pi * min(1, t * 1.25)) ** .7; m = (P[k] + P[k + 1]) / 2; d = P[k + 1] - P[k]; yaw = math.degrees(math.atan2(d[0], d[2])); s.blob(m, (r, r, np.linalg.norm(d) * .46), 'bone', n=6, k=4, rot=(-math.degrees(math.asin(d[1] / np.linalg.norm(d))), yaw, 0)); 4 < k < 36 and s.spike(m + [0, r * .6, 0], m + [-.12, r + .26 + .34 * math.sin(math.pi * t), 0], r * .42, 'bone', n=4, steps=1)
    for k in range(13, 27):                     # ribs, meeting the ground either side
        p = P[k]; g = math.sin(math.pi * (k - 12) / 15); w = .9 + 1.05 * g
        for q in (-1, 1):
            s.tube(bend([p + [0, .05, q * .12], p + [.05, .10 - .1 * g, q * w * .82], (p[0] + .16, p[1] * .55, p[2] + q * w), (p[0] + .28, max(.02, .10 + .5 * (1 - g)), p[2] + q * w * .74)], 6), [.10, .095, .09, .085, .08, .07, .04], 'bone', n=5)
    # the skull
    with s.at(P[-1] + [.45, -.12, .15], (0, 62, 0)):
        s.blob((0, .20, 0), (.52, .46, .66), 'bone', n=10, k=6); s.blob((0, .02, .86), (.36, .26, .74), 'bone', n=9, k=5); s.blob((0, .20, 1.42), (.17, .14, .20), 'bone', n=7, k=4)
        for q in (-1, 1):
            s.blob((q * .36, .26, .40), (.14, .19, .20), 'night', n=8, k=4); s.blob((q * .39, .26, .42), .07, 'spirit', n=7, k=4); s.blob((q * .13, .20, 1.52), (.05, .06, .07), 'night', n=6, k=3); s.spike((q * .30, .54, -.12), (q * .72, 1.20, -1.0), .17, 'bone', n=6, curl=(q * .10, .32, 0), steps=5); s.spike((q * .44, .20, -.20), (q * .86, .30, -.72), .12, 'bone', n=5, curl=(0, .1, 0), steps=3)
            [s.spike((q * (.32 - .03 * j), -.10, .50 + .20 * j), (q * (.33 - .03 * j), -.36 - .06 * (j % 2), .52 + .20 * j), .055, 'white', n=5, steps=1) for j in range(5)]
            s.tube(bend([(q * .40, -.10, -.1), (q * .40, -.52, .35), (q * .22, -.56, 1.05), (0, -.52, 1.42)], 7), [.10, .13, .12, .11, .10, .10, .09, .09], 'bone', n=6); [s.spike((q * (.36 - .05 * j), -.46, .46 + .22 * j), (q * (.35 - .05 * j), -.24, .47 + .22 * j), .045, 'white', n=4, steps=1) for j in range(4)]
    # a wing folded along the ground, and one propped up over the walk
    for q in (-1, 1):
        a = P[27] + [0, -.2, q * .2]; e = a + (vec(-1.0, .9, 2.1) if q > 0 else vec(-.8, -1.2, -1.9)); w = e + (vec(-2.0, .6, .9) if q > 0 else vec(-2.4, -.3, -.4)); s.tube([a, (a + e) / 2 + [0, .10, 0], e], [.15, .11, .13], 'bone', n=6); s.tube([e, (e + w) / 2 + [0, .08, 0], w], [.12, .08, .10], 'bone', n=6)
        for j in range(4):
            t = w + (vec(-2.6 + .5 * j, -1.6 - .35 * j, .4 + .55 * j) if q > 0 else vec(-2.6 + .55 * j, -.25, -.2 - .75 * j)); t[1] = max(t[1], .06); s.tube(bend([w, (w + t) / 2 + [0, .28, 0], t], 5), [.07, .06, .05, .045, .035, .02], 'bone', n=4)
    for q in (-1, 1):                           # feet
        for k, x in ((26, .5), (14, -.2)):
            a = P[k] + [0, -.5, q * .5]; f = vec(a[0] + x, .10, a[2] + q * 1.0); s.tube([a, (a[0] + x * 1.6, a[1] * .55, a[2] + q * .9), f], [.12, .10, .09], 'bone', n=5); [s.spike(f, f + [.42 * math.cos(b), -.05, .42 * math.sin(b)], .07, 'bone', n=4, steps=2) for b in (-.7, 0, .7)]


@prop(F, 64)
def EggNest(s):
    """Eggs of stone in a nest of sand, one with a light in it. 1.8 m. Glow."""
    mats(s, 99); s.lathe([(.95, 0), (.92, .22), (.66, .34), (.50, .18)], 'sandy', n=11); [s.blob((x, .34 + .04 * k, z), (.20, .28, .20), m, n=9, k=6, rot=(a, 0, b)) for k, (x, z, m, a, b) in enumerate(((-.22, .1, 'rock', 10, 14), (.24, .16, 'clay', -8, -16), (.02, -.24, 'spirit', 12, 0), (.36, -.18, 'rock', 20, -24), (-.36, -.22, 'sandy', -14, 20)))]; [s.blob((.86 * math.cos(a), .10, .86 * math.sin(a)), (.12, .10, .11), 'rock', n=6, k=3) for a in np.linspace(.2, TAU, 9)[:-1]]


@prop(F, 64, n=3)
def FossilSlab(s, i):
    """A slab of rock on a stand with something in it: 0 a coiled shell a metre across, 1 a school of fish, 2 a fern and a footprint. 1.8 high. Glow."""
    mats(s, 99); O = [(-.72, 0), (.70, .04), (.82, .60), (.66, 1.24), (.18, 1.46), (-.40, 1.36), (-.80, .92)]; s.slab(O, .22, 'clay', c=(0, .42, 0), rot=(-8, 0, 0), bulge=.03); [s.box((q * .5, .22, .02), (.10, .46, .52), 'wood') for q in (-1, 1)]; s.box((0, .10, .0), (1.2, .08, .10), 'wood')
    with s.at((0, .42, .13), (-8, 0, 0)):
        if i == 0:
            P = [vec(.50 * math.exp(-.155 * a) * math.cos(a), .70 + .50 * math.exp(-.155 * a) * math.sin(a), .03) for a in np.linspace(0, 13, 34)]; s.tube(P, [.115 * math.exp(-.155 * a) + .008 for a in np.linspace(0, 13, 34)], 'bone', n=6); [s.blob(P[k] + [0, 0, .07 * math.exp(-.05 * k)], .022, 'spirit', n=5, k=3) for k in range(0, 24, 3)]
        elif i == 1:
            for x, y, a, k in ((-.30, 1.05, 8, 1.0), (.25, .82, -6, 1.2), (-.12, .50, 4, .9), (.38, .36, 10, .8), (.30, 1.16, 0, .7)):
                with s.at((x, y, .03), (0, 0, a), k):
                    s.tube([(-.24, 0, 0), (.14, 0, 0)], .014, 'bone', n=4); [s.tube([(-.18 + .05 * j, 0, 0), (-.21 + .05 * j, .09 * (1 - j * .1) * q, 0)], .008, 'bone', n=3) for j in range(6) for q in (-1, 1)]; s.blob((.20, 0, 0), (.08, .06, .03), 'bone', n=6, k=4); s.blob((.21, .015, .03), .014, 'spirit', n=4, k=3); [s.tube([(-.24, 0, 0), (-.34, .09 * q, 0)], .012, 'bone', n=3) for q in (-1, 1)]
        else:
            s.tube(bend([(-.35, .15, .03), (-.28, .7, .03), (-.10, 1.2, .03)], 8), .016, 'moss', n=4); [s.tube([(-.34 + .025 * j, .25 + .11 * j, .03), (-.34 + .025 * j + q * (.24 - .02 * j), .36 + .11 * j, .03)], [.022, .008], 'moss', n=3) for j in range(8) for q in (-1, 1)]; s.blob((.34, .48, 0), (.16, .20, .04), 'dark', n=8, k=3); [s.blob((.34 + .13 * j, .74, 0), (.05, .10, .035), 'dark', n=6, k=3) for j in (-1, 0, 1)]


@prop(F, 64)
def DigBench(s):
    """A bench of brushes, picks and half a tooth, 2 m. Glow."""
    mats(s, 99); s.box((0, .82, 0), (2.0, .08, .80), 'plank'); leg4(s, 1.8, .6, .8, .05, 'wood'); s.box((-.45, .90, .02), (.70, .08, .48), 'sandy'); s.spike((-.62, .96, .04), (-.24, 1.04, -.04), .10, 'bone', n=6, curl=(0, .08, 0), steps=3); [s.tube([(.10 + .10 * k, .88, -.18), (.14 + .10 * k, .89, .14)], .014, 'wood', n=4) or s.blob((.145 + .10 * k, .89, .18), (.035, .02, .05), 'sandy', n=5, k=3) for k in range(4)]; lantern(s, (.74, .86, -.12), .42); s.tube([(.55, .90, .26), (.92, .90, .20)], .018, 'pole', n=4); s.tube([(.55, .82, .36), (.55, .95, .20)], [.010, .010], 'iron', n=4); open_book(s, (.34, .87, .24), .34, .24, (0, 15, 0))


# ------------------------------------------------------------------ the Wardrobe
@prop(F, 64, n=3)
def CostumeRail(s, i):
    """A rail of costumes on wheels, 2.2 m, everything from a cloud to a crocodile. @Cloth, Paint, Fabric."""
    mats(s, 99); [s.tube([(q * 1.05, .10, 0), (q * 1.05, 1.86, 0)], .03, 'brass', n=5) for q in (-1, 1)]; s.tube([(-1.12, 1.86, 0), (1.12, 1.86, 0)], .03, 'brass', n=5); [s.tube([(q * 1.05, .12, -.28), (q * 1.05, .12, .28)], .03, 'brass', n=5) for q in (-1, 1)]; [s.blob((q * 1.05, .05, e * .28), .05, 'coal', n=6, k=4) for q in (-1, 1) for e in (-1, 1)]; M = ('cloth', 'b1', 'tcloth', 'pad', 'b3', 'white', 'b5', 'hide', 'b2', 'red', 'gold', 'b4'); r = np.random.default_rng(6 + i)
    for k in range(12):
        x = -.92 + .168 * k; L = .8 + .55 * r.random(); w = .22 + .06 * r.random(); m = M[(k * 5 + 4 * i) % 12]; s.tube([(x, 1.86, 0), (x, 1.76, 0)], .008, 'iron', n=3)
        s.rings([[(x + .055 * a * g, y, w * b * g2) for a, b in ((-1, -.9), (0, -1.05), (1, -.9), (1.15, 0), (1, .9), (0, 1.05), (-1, .9), (-1.15, 0))] for y, g, g2 in ((1.74, .5, .45), (1.66, .9, .95), (1.3, 1.0, .85), (1.72 - L, 1.35, 1.15))], m, cap0=True); k % 4 == 1 and [s.blob((x, 1.70 - L + .07 * j, w * .3 * (-1) ** j), .03, 'gold', n=5, k=3) for j in range(4)]
    s.box((0, .20, 0), (2.0, .04, .40), 'wood'); [hat(s, (-.7 + .7 * k, .24, 0), .20, ('dark', 'pad', 'sandy')[(k + i) % 3], ('gold', 'red', 'white')[k]) for k in range(3)]


@prop(F, 64, ground=None)
def StarGlass(s):
    """A dressing-room mirror's frame: gilt, bulbs all round, a star on top; the glass is the game's (3.2 x 4, its middle at the origin). Glow."""
    mats(s, 99); s.box((0, 0, .02), (3.3, 4.1, .06), 'night'); [s.box((0, q * 2.1, .08), (3.6, .22, .16), 'gold', bevel=.03) for q in (-1, 1)]; [s.box((q * 1.7, 0, .08), (.22, 4.2, .16), 'gold', bevel=.03) for q in (-1, 1)]; [s.blob((q * 1.7, y, .20), .075, 'glow', n=7, k=4) for q in (-1, 1) for y in np.linspace(-1.8, 1.8, 9)]; [s.blob((x, 2.1, .20), .075, 'glow', n=7, k=4) for x in np.linspace(-1.35, 1.35, 7)]; s.slab(star(.42), .12, 'gold', c=(0, 2.52, .10)); [s.ringtube((q * .62, 2.38, .08), .22, .05, 'gold', n=9, k=4, arc=300, rot=(0, 0, 30 if q > 0 else 210)) for q in (-1, 1)]


@prop(F, 64, n=2)
def WigTable(s, i):
    """Wigs, crowns and beaks on their stands on a little table. Paint, Fabric, Glow."""
    mats(s, 99); s.lathe([(.30, 0), (.10, .08), (.07, .70), (.46, .78), (.46, .82)], 'wood', n=10); r = np.random.default_rng(i)
    for k, (x, z) in enumerate(((-.22, -.08), (.20, -.14), (.02, .20))):
        s.tube([(x, .82, z), (x, 1.0, z)], [.06, .03], 'brass', n=6); s.blob((x, 1.10, z), (.10, .13, .11), 'page', n=7, k=5); j = (k + i * 2) % 4
        if j == 0: [s.blob((x + .11 * math.cos(a), 1.12 + .10 * math.sin(3 * a), z + .11 * math.sin(a)), .07, 'gold' if i else 'white', n=6, k=4) for a in np.linspace(0, TAU, 7)[:-1]]; s.blob((x, 1.24, z), (.12, .08, .12), 'gold' if i else 'white', n=7, k=4)
        elif j == 1: s.belt((x, 1.20, z), .12, .12, .07, .012, 'gold', n=10); [s.spike((x + .12 * math.cos(a), 1.23, z + .12 * math.sin(a)), (x + .14 * math.cos(a), 1.36, z + .14 * math.sin(a)), .03, 'gold', n=4, steps=1) for a in np.linspace(0, TAU, 7)[:-1]]
        elif j == 2: s.spike((x, 1.10, z + .10), (x, 1.04, z + .36), .07, 'glow', n=5, curl=(0, .06, 0), steps=3); [s.spike((x, 1.22 + .02 * e, z - .04 * e), (x, 1.40 + .02 * e, z - .10 * e), .03, 'red', n=4, steps=1) for e in range(3)]
        else: hat(s, (x, 1.18, z), .18, 'pad', 'white')


# ------------------------------------------------------------------ the kitchen
@prop(F, 64)
def ClayOven(s):
    """A clay oven like half an egg, its mouth +z, bread on the paddle. 1.7 m. @Adobe, Glow."""
    mats(s, 99); s.box((0, .30, 0), (1.9, .60, 1.7), 'tadobe'); s.lathe([(.80, .60), (.84, .90), (.74, 1.30), (.46, 1.64), (.12, 1.80)], 'tadobe', n=12); s.slab([(-.30, 0), (.30, 0), (.30, .26), (.20, .42), (0, .50), (-.20, .42), (-.30, .26)], .10, 'coal', c=(0, .62, .80)); s.slab([(-.22, 0), (.22, 0), (.22, .22), (.14, .34), (0, .40), (-.14, .34), (-.22, .22)], .08, 'glow', c=(0, .64, .84)); s.lathe([(.12, 1.78), (.14, 2.0), (.10, 2.02)], 'clay', n=8); s.tube([(.46, .66, .72), (1.15, .74, 1.7)], .025, 'pole', n=4); s.box((.42, .66, .66), (.34, .03, .40), 'plank', rot=(0, 34, 0)); s.blob((.42, .72, .64), (.14, .08, .12), 'sandy', n=7, k=4); [s.blob((-.70 + .14 * k, .66, .62), (.10, .07, .10), 'sandy', n=6, k=4) for k in range(3)]; [s.tube([(-.7, .12 + .10 * j, .87), (-.2, .12 + .10 * j, .87)], .05, 'pole', n=5) for j in range(3)]


@prop(F, 64)
def StewPot(s):
    """A cauldron on a tripod over coals, a ladle stirring it by itself. 1.8 m. Glow."""
    mats(s, 99); [s.tube([(.75 * math.cos(a), 0, .75 * math.sin(a)), (0, 1.86, 0)], .03, 'iron', n=4) for a in (.5, 2.6, 4.7)]; s.tube([(0, 1.84, 0), (0, 1.14, 0)], .014, 'iron', n=3); s.ringtube((0, .98, 0), .38, .018, 'iron', n=10, k=3, arc=180); s.lathe([(.12, .40), (.36, .50), (.44, .76), (.38, .98), (.42, 1.02)], 'iron', n=11, cap1=False); s.tube([(0, .93, 0), (0, .95, 0)], .38, 'spirit', n=11); [s.blob((.18 * math.cos(a), .97, .18 * math.sin(a)), .05 + .02 * (a % 2), 'spirit', n=6, k=3) for a in (0, 1.6, 3.4, 4.8)]; s.tube([(.10, .96, .06), (.40, 1.56, .22)], .018, 'wood', n=4); [s.tube([(.4 * math.cos(a), .06, .4 * math.sin(a)), (-.2 * math.cos(a), .14, -.2 * math.sin(a))], .06, 'coal', n=5) for a in (0, 1.05, 2.1)]; [s.spike((.16 * math.cos(a), .10, .16 * math.sin(a)), (.12 * math.cos(a), .42 + .08 * (a % 2), .12 * math.sin(a)), .09, 'glow', n=5, steps=2) for a in (0, 2.1, 4.2)]


@prop(F, 64)
def SpiceWall(s):
    """Shelves of painted jars, plaits of garlic and peppers, copper pans. 2.6 x 2. Glow, Paint, Fabric."""
    mats(s, 99); [s.box((0, y, .16), (2.6, .06, .32), 'wood') for y in (.05, .68, 1.30)]; [s.box((q * 1.1, .9, .06), (.08, 1.9, .10), 'wood') for q in (-1, 1)]; s.tube([(-1.3, 1.86, .12), (1.3, 1.86, .12)], .03, 'pole', n=5); r = np.random.default_rng(9)
    for j, y in enumerate((.08, .71, 1.33)):
        x = -1.16
        while x < 1.15:
            h, q = .22 + .16 * r.random(), .07 + .05 * r.random(); m = ('clay', 'pad', 'b2', 'white', 'gold', 'cloth', 'glow')[int(r.integers(0, 7))]; s.tube([(x, y, .17), (x, y + h * .4, .17), (x, y + h * .8, .17), (x, y + h, .17)], [q * .7, q, q * .85, q * .5], m, n=8); s.blob((x, y + h, .17), (q * .5, .03, q * .5), 'wood', n=6, k=3); x += q * 2 + .05
    for x, m in ((-1.0, 'red'), (-.72, 'white'), (.1, 'red'), (.95, 'red')):
        [s.blob((x + .05 * (-1) ** k, 1.78 - .09 * k, .17), (.055, .07, .05), m, n=5, k=3) for k in range(6)]
    for x in (-.35, .45, .72):
        s.tube([(x, 1.84, .14), (x, 1.62, .15)], .012, 'iron', n=3); s.tube([(x, 1.50, .13), (x, 1.50, .19)], [.14, .12], 'brassy', n=10)


@prop(F, 64)
def TileCounter(s):
    """The kitchen's counter: painted tiles, a grindstone, dough, a cat's supper. 2.8 m. @Tile, @Adobe, Glow."""
    mats(s, 99); s.box((0, .46, 0), (2.8, .92, .78), 'tadobe'); s.box((0, .95, 0), (2.92, .08, .90), 'ttile'); s.box((0, .50, .40), (2.6, .42, .03), 'ttile'); y = .99; s.box((-.85, y + .06, 0), (.62, .12, .40), 'rock', rot=(6, 0, 0)); s.tube([(-1.05, y + .17, .02), (-.65, y + .17, .02)], .05, 'rock', n=6); [s.blob((-.05 + .22 * k, y + .05, .10 - .10 * (k % 2)), (.10, .06, .10), 'sandy', n=7, k=4) for k in range(3)]; s.tube([(.62, y, -.1), (.62, y + .10, -.1), (.62, y + .16, -.1)], [.12, .20, .19], 'clay', n=9); s.blob((.62, y + .16, -.1), (.17, .05, .17), 'moss', n=8, k=3); [s.blob((.56 + .10 * k, y + .20, -.12 + .05 * k), .05, 'red', n=6, k=4) for k in range(3)]; bottle(s, (1.05, y, .1), .34, .07, 'glow'); bottle(s, (1.22, y, -.05), .28, .06, 'moss'); s.tube([(.2, y + .02, .30), (.52, y + .02, .22)], [.03, .03], 'wood', n=6)


# ------------------------------------------------------------------ the Echo
@prop(F, 128)
def IronPress(s):
    """The press: columns, a great screw, an iron eagle that nods as it comes down. Paper goes through by itself. 2.8 m. Glow."""
    mats(s, 99); s.box((0, .20, 0), (2.0, .40, 1.2), 'coal', bevel=.04); [s.tube([(q * .72, .40, 0), (q * .72, .55, 0), (q * .72, 2.0, 0), (q * .72, 2.15, 0)], [.17, .11, .11, .17], 'iron', n=9) for q in (-1, 1)]; s.box((0, 2.24, 0), (1.9, .22, .46), 'coal', bevel=.03); s.box((0, .84, .10), (1.30, .10, 1.5), 'wood'); s.box((0, .92, .10), (1.10, .06, 1.1), 'steel'); s.box((0, 1.40, 0), (1.16, .16, .84), 'iron', bevel=.03); s.tube([(0, 1.46, 0), (0, 2.20, 0)], .10, 'steel', n=8); [s.ringtube((0, 1.56 + .11 * k, 0), .11, .022, 'steel', n=8, k=3, rot=(82, 0, 0)) for k in range(6)]; s.tube([(0, 1.62, 0), (1.15, 1.55, .42)], .035, 'iron', n=5); s.blob((1.18, 1.55, .43), .06, 'wood', n=6, k=4)
    s.blob((0, 2.56, 0), (.18, .22, .26), 'gold', n=8, k=5); s.blob((0, 2.80, .16), (.10, .11, .14), 'gold', n=7, k=4); s.spike((0, 2.80, .27), (0, 2.72, .42), .05, 'brass', n=4, curl=(0, .04, 0)); [s.sheet(lambda u, v, q=q: vec(q * (.12 + .72 * u), 2.58 + .42 * math.sin(u * 1.9) - .34 * v * (1 - .4 * u), -.06 - .10 * u), 5, 3, .03, 'gold') for q in (-1, 1)]; [s.blob((q * .05, 2.84, .26), .018, 'spirit', n=4, k=3) for q in (-1, 1)]
    s.sheet(lambda u, v: vec((u - .5) * .82, .965 + (.0 if v < .5 else .5 * (v - .5) ** 1.5), -.45 + 1.7 * v), 3, 8, .010, 'page'); [s.box((0, .975, -.30 + .13 * k), (.62 if k % 4 else .40, .004, .03), 'night') for k in range(7)]; [s.box((-1.25, .06 + .05 * k, .2), (.62, .045, .44), 'page', rot=(0, (k * 23) % 14 - 7, 0)) for k in range(9)]


@prop(F, 64)
def TypeCase(s):
    """A slanted case of type, letters escaping from it. 1.6 m. Glow."""
    mats(s, 99); [s.box((q * .72, .50, 0), (.08, 1.0, .60), 'wood') for q in (-1, 1)]; [s.box((0, .20 + .16 * k, .02), (1.36, .12, .54), 'plank') or s.blob((0, .20 + .16 * k, .30), .03, 'brass', n=5, k=3) for k in range(4)]
    with s.at((0, 1.06, 0), (24, 0, 0)):
        s.box((0, 0, 0), (1.6, .07, .82), 'wood'); [s.box((-.70 + .20 * a, .05, -.32 + .16 * b), (.17, .04, .13), 'dark') for a in range(8) for b in range(5)]; r = np.random.default_rng(1); [s.box((-.70 + .20 * r.integers(0, 8), .085, -.32 + .16 * r.integers(0, 5)), (.05, .05, .05), 'steel', rot=(0, r.uniform(0, 90), 0)) for _ in range(22)]
    [s.box((x, y, z), (.07, .07, .03), 'spirit', rot=(a, a * 2, a)) for x, y, z, a in ((-.3, 1.46, .1, 20), (.1, 1.62, 0, -15), (.42, 1.42, .16, 40))]


@prop(F, 64, ground=None)
def PaperLine(s):
    """Fresh pages pegged on a line, 4 m along x, still a little wet. From y 0."""
    mats(s, 99); f = lambda t: vec((t - .5) * 4.0, -.26 * (1 - (2 * t - 1) ** 2), 0); s.tube([f(k / 10) for k in range(11)], .010, 'rope', n=3)
    for k in range(7):
        p = f((k + .5) / 7); a = .06 * math.sin(k * 2.2); s.sheet(lambda u, v, p=p, a=a, k=k: vec(p[0] + (u - .5) * .44, p[1] - .60 * v, a * v + .03 * math.sin(v * 4 + k)), 2, 4, .008, 'page'); s.box((p[0], p[1] - .11, .02 + a * .2), (.34, .06, .006), 'night'); [s.box((p[0] - .02 * (j % 2), p[1] - .22 - .07 * j, .014 + a * (.36 + .11 * j)), (.32 - .04 * (j % 2), .02, .004), 'dark') for j in range(4)]; k % 2 and s.box((p[0], p[1] - .50, .03 + a * .8), (.24, .10, .004), ('clay', 'b2', 'moss')[k % 3]); [s.box((p[0] + q * .15, p[1] + .01, 0), (.025, .08, .03), 'wood') for q in (-1, 1)]


@prop(F, 64)
def PaperRolls(s):
    """Rolls of newsprint stacked, and bundles tied with string. 1.8 m."""
    mats(s, 99); [s.tube([(x, y, -.55), (x, y, .55)], .30, 'page', n=11) or s.tube([(x, y, .54), (x, y, .57)], .07, 'wood', n=6) for x, y in ((-.62, .30), (0, .30), (-.31, .83))]; [s.box((.72, .10 + .16 * k, .08 * (-1) ** k), (.54, .15, .74), 'page', rot=(0, 8 * (-1) ** k, 0)) for k in range(4)]; [s.box((.72, .36, z), (.56, .66, .02), 'rope') for z in (-.12, .14)]


# ------------------------------------------------------------------ the Story Well, the Singing Cave
@prop(F, 64, n=3)
def BookNiche(s, i):
    """Shelves cut in the rock and packed: books, scrolls in jars, a skull lamp that isn't a skull. 2.8 x 2.4. @Rock2, Glow."""
    mats(s, 99); s.box((0, 1.2, .02), (2.8, 2.4, .06), 'dark'); [s.box((q * 1.42, 1.2, .20), (.22, 2.5, .44), 'trock2') for q in (-1, 1)]; s.box((0, 2.46, .22), (3.06, .24, .48), 'trock2'); s.box((0, .06, .22), (3.0, .16, .50), 'trock2')
    for k in range(4):
        y = .14 + .58 * k; k and s.box((0, y - .04, .20), (2.68, .07, .40), 'trock2'); shelf(s, -1.30, .55 if (k + i) % 3 == 0 else 1.30, y, .34, .24, .28, .42, 40 + 7 * i + k)
        if (k + i) % 3 == 0:
            s.tube([(.82, y, .22), (.82, y + .30, .22), (.82, y + .36, .22)], [.14, .17, .13], 'clay', n=9); [s.tube([(.82 + .05 * a, y + .30, .22 + .04 * b), (.82 + .09 * a, y + .47, .22 + .06 * b)], .026, 'page', n=5) for a, b in ((-1, 0), (1, .5), (0, -1), (.2, 1))]; s.blob((1.14, y + .12, .24), (.10, .12, .10), 'spirit', n=8, k=5)


@prop(F, 64)
def StoryFire(s):
    """The fire the stories are told round: a ring of stones, and flames with shapes in them. 2 m. Glow."""
    mats(s, 99); [s.blob((.92 * math.cos(a), .16, .92 * math.sin(a)), (.22, .20, .18), 'rock', n=7, k=4, rot=(0, -math.degrees(a), 0)) for a in np.linspace(0, TAU, 12)[:-1]]; s.lathe([(.80, .04), (.70, .10), (0, .14)], 'coal', n=11); [s.tube([(.55 * math.cos(a), .12, .55 * math.sin(a)), (0, .62, 0)], .07, 'coal', n=5) for a in np.linspace(.3, .3 + TAU, 6)[:-1]]
    [s.spike((r * math.cos(a), .16, r * math.sin(a)), (r * .5 * math.cos(a + .5), h, r * .5 * math.sin(a + .5)), w, 'spirit', n=5, curl=(.10 * math.cos(a * 3), 0, .10 * math.sin(a * 2)), steps=4) for a, r, h, w in ((0, .1, 1.7, .22), (1.3, .34, 1.2, .16), (2.7, .36, 1.35, .17), (4.1, .32, 1.1, .16), (5.4, .36, 1.25, .16))]


@prop(F, 64)
def ReadLedge(s):
    """A hollow in the rock lined with blankets and just big enough for one and a book. 2 m, open at +z. @Rock2, @Cloth, Paint, Glow."""
    mats(s, 99); n = 9; None
    s.box((0, .24, .45), (2.0, .48, .92), 'trock2'); [s.box((q * 1.02, .86, .42), (.26, 1.30, .86), 'trock2', taper=(.7, 1)) for q in (-1, 1)]; s.box((0, .90, .03), (1.9, 1.3, .08), 'dark'); s.box((0, 1.60, .42), (2.1, .28, .88), 'trock2'); s.box((0, .52, .46), (1.76, .10, .84), 'tcloth'); cushion(s, (-.62, .78, .30), .50, .48, .20, 'pad', rot=(-10, 40, 0)); cushion(s, (.58, .74, .24), .44, .40, .18, 'cloth', rot=(-14, -24, 0)); open_book(s, (.12, .60, .56), .36, .26, (0, 20, 0)); lantern(s, (.80, .58, .62), .30)


@prop(F, 64)
def GuitarRack(s):
    """Guitars, a banjo and a fiddle on a stand, 1.9 m. Paint."""
    mats(s, 99); s.box((0, .12, 0), (1.9, .08, .40), 'wood'); [s.box((q * .92, .55, 0), (.06, .9, .34), 'wood') for q in (-1, 1)]; s.box((0, .94, -.10), (1.9, .06, .08), 'wood')
    for x, m, k in ((-.68, 'woodt', 0), (-.22, 'pad', 0), (.24, 'white', 1), (.68, 'wood', 2)):
        with s.at((x, .18, .06), (-9, 0, 0)):
            if k == 0: s.slab([(-.20, .02), (0, -.02), (.20, .02), (.24, .20), (.13, .36), (.17, .54), (.08, .64), (-.08, .64), (-.17, .54), (-.13, .36), (-.24, .20)], .10, m, bulge=.01); s.blob((0, .40, .06), (.055, .055, .01), 'night', n=8, k=3); s.box((0, .16, .06), (.18, .03, .02), 'dark'); s.box((0, .96, .03), (.05, .68, .03), 'dark'); s.box((0, 1.36, .02), (.09, .17, .03), 'dark')
            elif k == 1: s.tube([(0, .22, -.04), (0, .22, .05)], .21, m, n=14); s.belt((0, .22, 0), .215, .215, .10, .012, 'brass', n=14, tilt=(90, 0, 0)); s.box((0, .82, .02), (.045, .84, .03), 'wood'); s.box((0, 1.30, .02), (.08, .14, .03), 'wood')
            else: s.slab([(-.12, .02), (0, 0), (.12, .02), (.14, .14), (.07, .23), (.10, .36), (.05, .42), (-.05, .42), (-.10, .36), (-.07, .23), (-.14, .14)], .07, m, bulge=.015); s.box((0, .56, .03), (.035, .34, .025), 'dark'); s.ringtube((0, .76, .03), .03, .012, 'wood', n=6, k=3); s.tube([(.20, .02, .04), (.24, .78, .04)], .008, 'wood', n=3)


@prop(F, 64)
def SteamOrgan(s):
    """A calliope off the steamer: a boiler, two rows of whistles, keys that press themselves. 2.6 m. Glow, Paint."""
    mats(s, 99); s.box((0, .52, -.05), (2.6, 1.04, .90), 'pad', bevel=.04); [s.box((x, .52, .41), (.58, .70, .03), 'gold') for x in (-.95, -.32, .32, .95)]; [s.box((x, .52, .425), (.48, .60, .02), 'pad') for x in (-.95, -.32, .32, .95)]; s.box((0, .86, .54), (1.6, .08, .30), 'wood'); [s.box((-.72 + .096 * k, .91, .54), (.085, .03, .26), 'page') for k in range(16)]; [s.box((-.67 + .096 * k, .94, .48), (.045, .03, .14), 'night') for k in range(15) if k % 7 not in (2, 6)]
    for k in range(13):
        x = -1.15 + .19 * k; h = .55 + 1.15 * (1 - abs(k - 6) / 6) ** .8; s.tube([(x, 1.04, -.18), (x, 1.12, -.18), (x, 1.14, -.18), (x, 1.04 + h, -.18)], [.035, .035, .075, .075], 'brassy', n=8); s.blob((x, 1.06 + h, -.18), (.075, .06, .075), 'brassy', n=7, k=3); s.box((x, 1.24, -.11), (.08, .05, .02), 'night'); k % 3 == 0 and s.blob((x, 1.22 + h, -.18), (.09, .10, .09), 'spirit', n=6, k=4)
    [s.tube([(-1.12 + .28 * k, 1.04, .12), (-1.12 + .28 * k, 1.34 + .10 * (k % 3), .12)], .05, 'brass', n=7) for k in range(9)]; s.tube([(-1.35, .5, -.2), (-1.55, .5, -.2), (-1.55, 1.7, -.2)], .07, 'brassy', n=6)


@prop(F, 64)
def TubDrums(s):
    """Washtubs, a kettle and a cartwheel, made into drums. 1.8 m. Paint."""
    mats(s, 99); s.tube([(0, .46, -.20), (0, .46, .16)], [.44, .44], 'tin', n=14); s.tube([(0, .46, .15), (0, .46, .18)], .40, 'page', n=14); s.slab(star(.20), .02, 'pad', c=(0, .46, .195))
    for x, z, h, r, m in ((-.58, .10, .72, .24, 'brassy'), (.56, .12, .70, .26, 'tin'), (-.20, -.05, 1.02, .16, 'pad'), (.24, -.05, 1.02, .16, 'pad')):
        s.tube([(x, h - .24, z), (x, h, z)], [r * .9, r], m, n=10); s.tube([(x, h, z), (x, h + .02, z)], r * .94, 'page', n=10); h < .9 and [s.tube([(x + r * .7 * math.cos(a), h - .22, z + r * .7 * math.sin(a)), (x + r * .95 * math.cos(a), 0, z + r * .95 * math.sin(a))], .018, 'iron', n=3) for a in (0, 2.1, 4.2)]
    s.tube([(.86, 0, -.2), (.80, 1.42, -.1)], .02, 'iron', n=4); s.tube([(.80, 1.42, -.1), (.79, 1.45, -.1)], [.30, .05], 'brass', n=12); s.tube([(-.88, 0, -.2), (-.84, 1.22, -.1)], .02, 'iron', n=4); s.tube([(-.84, 1.22, -.1), (-.83, 1.25, -.1)], [.26, .05], 'brass', n=12)


@prop(F, 64)
def SingHorn(s):
    """What you sing into on the stage: a brass horn on a stand. Glow."""
    mats(s, 99); s.lathe([(.24, 0), (.22, .05), (.04, .10), (.03, 1.30)], 'brass', n=8); s.tube(bend([(0, 1.30, 0), (0, 1.48, .02), (0, 1.52, .12), (0, 1.54, .28)], 5), [.03, .03, .035, .05, .09, .15], 'brassy', n=9); s.blob((0, 1.54, .26), (.10, .10, .04), 'spirit', n=8, k=3)


@prop(F, 64, n=4, ground=None)
def BandAir(s, i):
    """The band, playing by itself in the air: 0 a banjo, 1 a fiddle and its bow, 2 a bass, 3 a squeeze box. Its middle at the origin. Paint, Glow."""
    mats(s, 99)
    if i == 0: s.tube([(0, -.28, -.05), (0, -.28, .05)], .24, 'white', n=14); s.belt((0, -.28, 0), .245, .245, .11, .012, 'brass', n=14, tilt=(90, 0, 0)); s.box((0, .34, .02), (.05, .84, .03), 'wood'); s.box((0, .84, .02), (.10, .18, .03), 'wood'); [s.tube([(-.02 + .013 * k, -.40, .06), (-.02 + .013 * k, .80, .045)], .003, 'spirit', n=3) for k in range(4)]
    elif i == 1: s.slab([(-.15, -.34), (0, -.36), (.15, -.34), (.17, -.20), (.09, -.10), (.13, .06), (.06, .14), (-.06, .14), (-.13, .06), (-.09, -.10), (-.17, -.20)], .08, 'woodt', bulge=.02); s.box((0, .30, .03), (.04, .36, .03), 'dark'); s.ringtube((0, .52, .02), .035, .014, 'wood', n=7, k=3); s.tube([(-.42, -.02, .12), (.46, .08, .12)], .009, 'wood', n=3); s.tube([(-.40, -.05, .12), (.45, .05, .12)], .004, 'spirit', n=3)
    elif i == 2: s.slab([(-.34, -.86), (0, -.90), (.34, -.86), (.40, -.52), (.22, -.26), (.30, .06), (.12, .24), (-.12, .24), (-.30, .06), (-.22, -.26), (-.40, -.52)], .24, 'wood', bulge=.04); s.box((0, .62, .10), (.07, .84, .05), 'dark'); s.ringtube((0, 1.10, .08), .07, .025, 'wood', n=8, k=4); [s.tube([(-.03 + .02 * k, -.60, .19), (-.03 + .02 * k, 1.05, .13)], .005, 'spirit', n=3) for k in range(4)]; [s.slab([(-.02, -.12), (.02, -.12), (.02, .12), (-.02, .12)], .01, 'night', c=(q * .17, -.36, .17)) for q in (-1, 1)]; s.tube([(0, -.90, 0), (0, -1.05, 0)], .02, 'steel', n=4)
    else:
        for q in (-1, 1): s.box((q * .28, 0, 0), (.12, .44, .26), 'pad', bevel=.02); s.box((q * .345, 0, 0), (.02, .36, .20), 'gold')
        for k in range(6): s.box((-.19 + .076 * k, .015 * math.sin(k * 1.2), 0), (.05, .40 - .03 * (k % 2), .24 - .03 * (k % 2)), ('red', 'dark')[k % 2])
        [s.blob((.36, .13 - .065 * k, .04 * (-1) ** k), .018, 'spirit', n=4, k=3) for k in range(5)]


# ------------------------------------------------------------------ the Hot Spring, the Depot, the glass garden
@prop(F, 64)
def TowelShelf(s):
    """Towels rolled and folded, soap, a jar of salts. 1.6 x 1.8. Glow, Paint, Fabric."""
    mats(s, 99); [s.box((q * .78, .9, .20), (.06, 1.8, .40), 'wood') for q in (-1, 1)]; [s.box((0, y, .20), (1.52, .05, .40), 'wood') for y in (.10, .66, 1.22, 1.78)]; M = ('white', 'cloth', 'pad', 'page')
    [s.tube([(-.60 + .24 * k, .24 + .20 * j, .04), (-.60 + .24 * k, .24 + .20 * j, .38)], .105, M[(k + j) % 4], n=9) for k in range(6) for j in range(2) if k + j < 6]; [s.box((-.48 + .48 * k, .72 + .08 * j, .20), (.40, .07, .32), M[(k + j * 3) % 4], bevel=.015) for k in range(3) for j in range(4)]; [jar(s, (-.55 + .26 * k, 1.25, .2), .26, .09, ('glow', 'pad', 'white', 'glow', 'cloth')[k]) for k in range(5)]; [s.box((-.3 + .3 * k, 1.85, .2), (.18, .09, .12), ('b3', 'white', 'b5')[k], bevel=.02) for k in range(3)]


@prop(F, 64)
def StoneBed(s):
    """A warm stone to lie on, bent to the shape of somebody lying down, tiled, a towel spread on it, another rolled up for a pillow. 2 m, head at -z. Fabric, @Tile."""
    mats(s, 99); P = [(-1.02, .10), (-1.06, .62), (-1.00, .86), (-.86, .88), (-.60, .60), (-.30, .38), (.02, .33), (.34, .42), (.62, .44), (.90, .32), (1.02, .24), (1.04, .06)]; top = lambda z: np.interp(z, [p[0] for p in P], [p[1] for p in P])
    s.rings([[(x, y * k, z * (1 if k == 1 else .985)) for z, y in P] + [(x, 0, .92), (x, 0, -.92)] for x, k in ((-.47, .94), (-.43, 1), (.43, 1), (.47, .94))], 'ttile', crease=26)
    s.sheet(lambda u, v: vec((u - .5) * .74, top(-.92 + 1.84 * v) + .035, -.92 + 1.84 * v), 2, 11, .03, 'cloth'); s.tube([(-.34, .93, -.90), (.34, .93, -.90)], .09, 'white', n=8); s.tube([(q * .34, .93 + .05 * math.sin(a), -.90 + .05 * math.cos(a)) for q in (1,) for a in np.linspace(0, 9, 8)], .012, 'cloth', n=3)


@prop(F, 64)
def CopperTub(s):
    """A copper bath on feet with bubbles up to the rim. 1.7 m along z. Glow."""
    mats(s, 99); s.rings([s.ring((0, y, 0), a, b, 14, 2.4) for y, a, b in ((.10, .26, .56), (.22, .36, .70), (.52, .42, .78), (.66, .44, .82))], 'brassy', cap1=False); s.rings([s.ring((0, y, 0), a, b, 14, 2.4) for y, a, b in ((.66, .44, .82), (.72, .48, .86), (.66, .40, .78))], 'brassy', cap0=False, cap1=False); s.rings([s.ring((0, .60, 0), .40, .78, 14, 2.4), s.ring((0, .63, 0), .39, .76, 14, 2.4)], 'spirit'); r = np.random.default_rng(3); [s.blob((r.uniform(-.28, .28), .66 + .07 * r.random(), r.uniform(-.6, .6)), .08 + .08 * r.random(), 'white', n=7, k=4) for _ in range(12)]; [s.blob((a * .28, .06, b * .5), (.08, .08, .10), 'brass', n=6, k=4) for a in (-1, 1) for b in (-1, 1)]; s.tube(bend([(0, .5, -.95), (0, 1.0, -.95), (0, 1.02, -.72), (0, .92, -.66)], 6), .035, 'brass', n=5)


@prop(F, 64)
def StationBench(s):
    """A waiting-room bench, two backs together, 2.4 m; seats face +z and -z. Paint."""
    mats(s, 99); [s.tube(bend([(x, 0, q * .56), (x, .44, q * .54), (x, .50, q * .12), (x, 1.12, q * .04)], 6), .04, 'iron', n=5) for x in (-1.1, 0, 1.1) for q in (-1, 1)]; [s.box((0, .46, q * (.20 + .13 * k)), (2.4, .04, .11), 'plank') for q in (-1, 1) for k in range(3)]; [s.box((0, .66 + .16 * k, q * (.12 - .025 * k)), (2.4, .12, .035), 'plank', rot=(q * -6, 0, 0)) for q in (-1, 1) for k in range(3)]; s.box((0, 1.16, 0), (2.4, .07, .14), 'pad')


@prop(F, 64)
def TicketCage(s):
    """The ticket window, 3 m: a counter, a brass arch, racks of tickets to places that aren't there now. The clerk's at -z. Glow, Paint."""
    mats(s, 99); s.box((0, .55, 0), (3.0, 1.10, .50), 'pad', bevel=.02); s.box((0, 1.14, .05), (3.1, .08, .72), 'wood'); [s.box((x, 2.0, 0), (.16, 1.8, .30), 'pad') for x in (-1.42, 1.42)]; s.box((0, 2.86, 0), (3.1, .26, .40), 'pad'); [s.box((x, 2.0, -.02), (.10, 1.6, .10), 'wood') for x in (-.55, .55)]; [s.tube([(x0 + .115 * k, 1.18, 0), (x0 + .115 * k, 2.72, 0)], .012, 'brass', n=4) for x0 in (-1.32, .62) for k in range(7)]; s.ringtube((0, 2.10, 0), .48, .03, 'brass', n=12, k=4, arc=180); [s.tube([(-.36 + .18 * k, 2.10 + .30, 0), (-.36 + .18 * k, 2.72, 0)], .012, 'brass', n=4) for k in range(5)]
    [s.blob((x, 2.86, .22), .05, 'glow', n=6, k=3) for x in np.linspace(-1.3, 1.3, 9)]; s.box((-.95, 1.32, -.30), (.6, .34, .08), 'plank'); [s.box((-1.16 + .14 * a, 1.24 + .12 * b, -.25), (.10, .09, .02), ('page', 'pad', 'b2', 'gold')[(a + b) % 4]) for a in range(4) for b in range(3)]; s.box((.9, 1.26, .12), (.16, .16, .16), 'brass'); s.tube([(.9, 1.34, .12), (.9, 1.46, .12)], .03, 'wood', n=5)


@prop(F, 64, n=2)
def Luggage(s, i):
    """Trunks, bags and a birdcage waiting for a train. 1.8 m. Paint, Fabric, Glow."""
    mats(s, 99)
    if i == 0:
        s.box((-.30, .28, 0), (1.1, .56, .66), 'hide', bevel=.03); [s.box((-.30 + q * .36, .28, 0), (.06, .60, .70), 'brass') for q in (-1, 1)]; s.box((-.22, .74, .02), (.86, .34, .52), 'pad', bevel=.04, rot=(0, 9, 0)); s.box((-.30, 1.04, 0), (.60, .26, .40), 'cloth', bevel=.04, rot=(0, -12, 0)); s.ringtube((-.30, 1.18, 0), .10, .02, 'dark', n=8, k=3, arc=180); s.box((.62, .22, .10), (.50, .44, .34), 'wood', bevel=.03, rot=(0, 24, 0)); lantern(s, (.62, .45, .10), .34)
    else:
        s.lathe([(.22, 0), (.27, .10), (.27, .40), (.20, .58), (.10, .70)], 'hide', n=9); s.box((-.62, .20, .05), (.60, .40, .44), 'cloth', bevel=.05, rot=(0, -14, 0)); s.box((-.62, .52, .05), (.46, .24, .34), 'dark', bevel=.03, rot=(0, 16, 0)); s.tube([(.56, 0, 0), (.56, .05, 0)], .24, 'brass', n=11); [s.tube([(.56 + .22 * math.cos(a), .05, .22 * math.sin(a)), (.56 + .22 * math.cos(a), .46, .22 * math.sin(a)), (.56, .68, 0)], .008, 'brass', n=3) for a in np.linspace(0, TAU, 11)[:-1]]; s.blob((.56, .28, 0), (.07, .09, .11), 'spirit', n=7, k=4); s.blob((.56, .38, .08), .05, 'spirit', n=6, k=4); s.ringtube((.56, .72, 0), .05, .010, 'brass', n=7, k=3)


@prop(F, 64)
def Telegraph(s):
    """The telegraph desk: a key that taps by itself, a mile of paper tape, batteries that glow. 1.8 m. Glow."""
    mats(s, 99); s.box((0, .78, 0), (1.8, .07, .84), 'plank'); leg4(s, 1.6, .64, .76, .045, 'wood'); s.box((-.42, .85, .14), (.34, .06, .18), 'wood'); s.tube([(-.56, .90, .14), (-.28, .93, .14)], .014, 'brass', n=4); s.blob((-.27, .94, .14), .03, 'night', n=6, k=4); [jar(s, (.30 + .20 * k, .82, -.24), .28, .08, 'glow', 'coal') for k in range(3)]; s.tube([(.30, 1.14, -.24), (.50, 1.24, -.24), (.70, 1.14, -.24), (.1, 1.0, 0), (-.3, .9, .1)], .010, 'red', n=3); s.ringtube((.16, 1.02, .02), .16, .03, 'page', n=12, k=3); s.tube([(.16, .82, .02), (.16, 1.02, .02)], .02, 'brass', n=4); P = bend([(.16, .87, .05), (.34, .84, .22), (.50, .84, .40), (.56, .50, .48), (.40, .10, .58), (.10, .03, .72), (-.25, .06, .62), (-.45, .03, .80)], 18); s.tube(P, .030, 'page', n=3, flat=(1, .15)); s.box((-.1, 1.30, -.38), (1.3, .60, .04), 'plank'); [s.box((-.55 + .30 * k, 1.32 + .06 * (-1) ** k, -.35), (.24, .30, .01), 'page', rot=(0, 0, 5 * (-1) ** k)) for k in range(4)]


@prop(F, 128)
def ToyTown(s):
    """The town again, on a table, with a track round it for a train as long as your hand (the game runs it round). 3 x 2. Glow, Paint."""
    mats(s, 99); s.box((0, .80, 0), (3.0, .10, 2.0), 'wood', bevel=.02); [s.box((a * 1.3, .38, b * .82), (.14, .76, .14), 'wood') for a in (-1, 1) for b in (-1, 1)]; s.box((0, .87, 0), (2.8, .05, 1.8), 'sandy'); y = .895
    s.rings([[(1.22 * k * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), y + h, .74 * k * math.copysign(abs(math.sin(a)) ** .55, math.sin(a))) for a in np.linspace(0, TAU, 29)[:-1]] for k, h in ((.955, 0), (.955, .02), (1.045, .02), (1.045, 0))], 'dark', cap0=False, cap1=False); [s.rings([[(1.22 * (k + e) * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), y + h, .74 * (k + e) * math.copysign(abs(math.sin(a)) ** .55, math.sin(a))) for a in np.linspace(0, TAU, 29)[:-1]] for e, h in ((-.008, .02), (-.008, .035), (.008, .035), (.008, .02))], 'steel', cap0=False, cap1=False) for k in (.975, 1.025)]
    s.tube(bend([(-.72, y - .02, -.10), (-.60, y + .34, -.10), (0, y + .52, -.10), (.60, y + .34, -.10), (.72, y - .02, -.10)], 12), [.12] + [.09] * 11 + [.12], 'clay', n=6)
    for k, (x, z, m) in enumerate(((-.62, .32, 'red'), (-.38, .36, 'gold'), (-.14, .34, 'pad'), (.12, .36, 'b2'), (.38, .33, 'white'), (.62, .36, 'red'), (-.5, -.44, 'b4'), (-.2, -.46, 'sandy'), (.3, -.44, 'pad'), (.6, -.42, 'moss'))):
        s.box((x, y + .08, z), (.18, .16, .16), m); s.box((x, y + .19, z + .07 * (1 if z > 0 else -1) * -1), (.20, .10, .02), m); s.box((x, y + .06, z - .085 * (1 if z > 0 else -1)), (.05, .07, .01), 'glow')
    s.box((0, y + .05, .08), (.62, .07, .15), 'white'); s.box((0, y + .11, .08), (.46, .06, .12), 'white'); [s.tube([(-.20, y + .1, .08 + q * .03), (-.20, y + .26, .08 + q * .03)], .012, 'night', n=5) for q in (-1, 1)]; [s.tube([(x, y, z), (x, y + .10, z)], .016, 'moss', n=5) for x, z in ((.9, .5), (-.95, -.5), (.95, -.4), (-.9, .52), (.85, .1), (-.86, .05))]


@prop(F, 64)
def StationClock(s):
    """A great clock on an iron arm, two faces, two minutes behind. Hangs out over your head: its foot's on the wall at the origin, its middle 1.3 out. Glass."""
    mats(s, 99); s.tube([(0, .3, 0), (0, .55, .5), (0, .55, 1.3)], .05, 'iron', n=5); s.tube([(0, -.2, 0), (0, .1, .5), (0, .5, .9)], .035, 'iron', n=4); s.box((0, .05, .02), (.24, .9, .05), 'iron'); s.tube([(-.14, 0, 1.3), (.14, 0, 1.3)], .50, 'iron', n=16); [s.tube([(q * .14, 0, 1.3), (q * .17, 0, 1.3)], .43, 'glass', n=16) for q in (-1, 1)]; [s.box((q * .18, .36 * math.cos(a), 1.3 + .36 * math.sin(a)), (.012, .08, .03), 'night', rot=(math.degrees(a), 0, 0)) for q in (-1, 1) for a in np.linspace(0, TAU, 13)[:-1]]; [s.box((q * .19, .12, 1.38), (.012, .30, .04), 'night', rot=(34, 0, 0)) or s.box((q * .19, .10, 1.20), (.012, .24, .05), 'night', rot=(-46, 0, 0)) for q in (-1, 1)]


@prop(F, 64, n=5)
def GreatCactus(s, i):
    """Cacti nobody else has: 0 a crested fan, 1 a cluster of columns in flower, 2 a ball as big as a table, 3 a prickly pear taller than you, 4 an organ pipe that hums. Leaf, Petal, Glow."""
    mats(s, 99); r = np.random.default_rng(i)
    def rib(P, R, n=8, m='leaf2'):
        P = [np.array(p, float) for p in P]; s.tube(P, R, 'moss2', n=n)
    s.paint('moss2', 'plain', C(1, 1, 1), slot='Leaf', brush=.35); s.paint('spine', 'plain', C(1, .92, .72))
    def bloom(p, k=.10):
        p = np.array(p, float); [s.spike(p, p + [k * 1.3 * math.cos(a), k * .9, k * 1.3 * math.sin(a)], k * .45, 'blossom', n=4, steps=1, flat=(1, .4)) for a in np.linspace(0, TAU, 7)[:-1]]; s.blob(p + [0, k * .35, 0], k * .32, 'spirit', n=6, k=3)
    if i == 0:
        s.tube([(0, 0, 0), (0, .8, 0)], [.30, .24], 'moss2', n=9); s.sheet(lambda u, v: vec((u - .5) * 2.1 * (.35 + .65 * v), .7 + 1.35 * v - .35 * (abs(u - .5) * 2) ** 2 * v, .16 * math.sin(u * 19) * v), 16, 5, .22, 'moss2'); [bloom(((u - .5) * 2.0, 2.08 - .33 * (abs(u - .5) * 2) ** 2, .16 * math.sin(u * 19)), .11) for u in (.12, .3, .5, .68, .88)]
    elif i == 1:
        for k in range(8):
            a = k * 2.4; q = .12 + .11 * k ** .8; h = 2.2 - .20 * k; x, z = q * 1.3 * math.cos(a), q * 1.3 * math.sin(a); s.tube([(x, 0, z), (x * 1.15, h * .5, z * 1.15), (x * 1.2, h, z * 1.2)], [.13, .15, .12], 'moss2', n=7); s.blob((x * 1.2, h, z * 1.2), (.12, .08, .12), 'moss2', n=7, k=4); k % 2 == 0 and bloom((x * 1.2, h + .07, z * 1.2), .10)
    elif i == 2:
        s.blob((0, .56, 0), (.70, .62, .70), 'moss2', n=16, k=7, shape=lambda p: p * (1 + .07 * math.cos(8 * math.atan2(p[2], p[0])))); [s.spike((.68 * math.cos(a) * math.cos(e), .56 + .60 * math.sin(e), .68 * math.sin(a) * math.cos(e)), (.86 * math.cos(a) * math.cos(e), .56 + .76 * math.sin(e), .86 * math.sin(a) * math.cos(e)), .014, 'spine', n=3, steps=1) for a in np.linspace(0, TAU, 9)[:-1] for e in (-.2, .3, .8)]; [bloom((.20 * math.cos(a), 1.12, .20 * math.sin(a)), .13) for a in (0, 2.1, 4.2)]
    elif i == 3:
        def pad(p, a, b, k):
            with s.at(p, (0, b, a), k):
                s.blob((0, .36, 0), (.27, .38, .07), 'moss2', n=9, k=5)
        for p, a, b, k in (((0, -.1, 0), 0, 0, 1.4), ((-.1, .85, 0), 26, 10, 1.15), ((.18, .85, .04), -30, -14, 1.2), ((-.42, 1.55, .02), 44, 30, .85), ((-.28, 1.62, 0), 2, -20, .9), ((.52, 1.50, 0), -52, 18, .85), ((.40, 1.66, .05), -10, 26, .95), ((.42, 2.35, .05), -26, 0, .6), ((-.30, 2.25, 0), 18, 10, .6)):
            pad(p, a, b, k)
        [s.blob((x, y, z), (.06, .08, .06), 'blossom', n=6, k=4) for x, y, z in ((-.98, 2.0, .02), (-.85, 2.1, 0), (-.34, 2.42, 0), (1.1, 1.96, 0), (.55, 2.6, .05), (.75, 2.62, .05), (-.42, 2.7, 0))]
    else:
        for k in range(9):
            a = k * TAU / 9; h = 1.5 + 1.2 * ((k * 5) % 9) / 9; x, z = .55 * math.cos(a), .55 * math.sin(a); s.tube(bend([(x * .3, 0, z * .3), (x, .35, z), (x * 1.1, h * .6, z * 1.1), (x * 1.1, h, z * 1.1)], 5), [.14, .15, .14, .14, .13, .12], 'moss2', n=7); s.blob((x * 1.1, h, z * 1.1), (.12, .07, .12), 'spirit', n=7, k=3)


@prop(F, 64, n=2, ground=None)
def DanceCactus(s, i):
    """A potted cactus that dances: 0 with maracas, 1 with a hat. Leaf, Pot, Petal, Glow."""
    mats(s, 99); s.paint('moss2', 'plain', C(1, 1, 1), slot='Leaf', brush=.35); s.lathe([(.20, 0), (.28, .30), (.31, .33), (.27, .36)], 'clay', n=9); s.tube([(0, .32, 0), (0, .8, 0), (0, 1.25, 0)], [.17, .19, .16], 'moss2', n=8); s.blob((0, 1.25, 0), (.16, .12, .16), 'moss2', n=8, k=4)
    for q in (-1, 1):
        u = 1 if (q > 0) == (i == 0) else .3; s.tube(bend([(q * .14, .78, 0), (q * .38, .76, 0), (q * .42, .76 + .34 * u, .02), (q * .40, 1.0 + .22 * u, .03)], 6), [.08] * 7, 'moss2', n=6); i == 0 and (s.tube([(q * .40, 1.0 + .22 * u, .03), (q * .42, 1.18 + .22 * u, .05)], .015, 'wood', n=4) or s.blob((q * .43, 1.27 + .22 * u, .06), (.07, .09, .07), 'red', n=7, k=4))
        s.blob((q * .06, 1.10, .155), .028, 'night', n=5, k=3)
    s.tube([(-.05, 1.0, .175), (0, .97, .185), (.05, 1.0, .175)], .010, 'night', n=3); (hat(s, (0, 1.32, 0), .30, 'sandy', 'red') if i else [s.blob((.10 * math.cos(a), 1.36, .10 * math.sin(a)), (.05, .05, .05), 'blossom', n=5, k=3) for a in np.linspace(0, TAU, 6)[:-1]])


@prop(F, 64)
def GlassCase(s):
    """A glass case with a whole little desert in it, a storm in one corner. 1.2 m. Leaf, Glow."""
    mats(s, 99); s.box((0, .40, 0), (1.2, .08, .70), 'wood'); leg4(s, 1.0, .5, .38, .035, 'brass'); s.box((0, .50, 0), (1.12, .14, .62), 'sandy'); [s.box((a * .57, .86, b * .32), (.03, .72, .03), 'brass') for a in (-1, 1) for b in (-1, 1)]; [s.box((0, 1.22, b * .32), (1.17, .03, .03), 'brass') for b in (-1, 1)]; [s.box((a * .57, 1.22, 0), (.03, .03, .66), 'brass') for a in (-1, 1)]; [s.tube([(x, .56, z), (x, .56 + h, z)], .035, 'moss', n=5) for x, z, h in ((-.3, .1, .26), (-.12, -.12, .18), (.05, .12, .12))]; s.blob((.32, .60, -.06), (.16, .12, .12), 'clay', n=7, k=4); s.blob((.30, 1.06, 0), (.18, .07, .14), 'coal', n=8, k=4); s.tube([(.28, 1.0, 0), (.33, .90, .02), (.27, .84, 0), (.31, .74, .01)], .010, 'spirit', n=3)
