"""What people have left standing about the streets: barrels, carts, wells, ovens, boats, scrap. Fronts face +Z; wall pieces hang on
z = 0. Slots the streets colour: Paint, Pot, Globe, Flame, Roof, Glow, Ball."""
import math

import numpy as np

from people import BRASS, IRON, dk, lt
from props import prop
from props_green import card, clump, greens, rnd
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

S = 'Street'
WOOD = C(.55, .37, .22)


def stuff(s):
    s.paint('wood', 'wood', WOOD, grain='t'); s.paint('woodx', 'wood', WOOD, grain='x'); s.paint('woody', 'wood', WOOD, grain='y'); s.paint('plank', 'wood', lt(WOOD, .12), grain='x', planks=4); s.paint('end', 'wood', C(.80, .62, .40), grain='y'); s.paint('dkwood', 'wood', dk(WOOD, .35), grain='t')
    s.paint('iron', 'metal', C(.30, .30, .36), rust=C(.46, .28, .18), rust_at=.68); s.paint('brass', 'metal', BRASS); s.paint('rust', 'metal', C(.58, .36, .24), rust=C(.42, .24, .16), rust_at=.45); s.paint('steel', 'metal', C(.62, .64, .70)); s.paint('dark', 'plain', C(.10, .08, .11))
    s.paint('stone', 'stone', C(.64, .62, .62), crack=7); s.paint('rope', 'rope', C(.74, .58, .36)); s.paint('sack', 'cloth', C(.80, .66, .44), folds=5, patches=True); s.paint('straw', 'straw', C(.92, .76, .36)); s.paint('coal', 'stone', C(.17, .16, .20), crack=9); s.paint('ember', 'glow', C(1, .42, .10), hot=C(1, .92, .5))
    s.paint('water', 'glass', C(.22, .42, .56)); s.paint('paint', 'plain', C(.96, .96, .96), slot='Paint', brush=.25); s.paint('glow', 'glow', C(1, 1, 1), slot='Glow'); s.paint('globe', 'glow', C(1, 1, 1), slot='Globe'); s.paint('flame', 'glow', C(1, 1, 1), slot='Flame', cool=C(.8, .7, .7)); s.paint('wax', 'plain', C(.96, .92, .78))
    s.paint('potg', 'stone', C(.95, .95, .95), slot='Pot', crack=9.0); s.paint('bone', 'plain', C(.94, .90, .76)); s.paint('leather', 'leather', C(.42, .27, .17)); s.paint('dial', 'paper', C(.97, .94, .84)); s.paint('red', 'metal', C(.80, .16, .14)); s.paint('gem', 'gem', C(.95, .97, 1), slot='Glow', glow=.6)


def fire(s, c, r, h, n=5, mat='flame'):
    for k in range(n):
        a = k * 2.4; q = 0 if k == 0 else r * .55
        b = vec(c[0] + math.cos(a) * q, c[1], c[2] + math.sin(a) * q); hh = h * (1 if k == 0 else .52 + .1 * (k % 3))
        s.tube([b, b + [0, hh * .35, 0], b + [math.cos(a) * r * .15, hh * .7, math.sin(a) * r * .15], b + [math.cos(a) * r * .3, hh, 0]], [r * .30, r * (.62 if k == 0 else .42), r * .28, .002], mat, n=5)


def wheel(s, c, r, axis='x', spokes=8, rim='wood', tyre='iron', hub='iron', w=.07, yaw=0):
    """A spoked wheel, its axle along x (or z)."""
    with s.at(c, euler(0, yaw + (0 if axis == 'x' else 90), 0) @ euler(0, 0, 90)):
        s.lathe([(r * .84, -w * .45), (r * .97, -w * .5), (r * .97, w * .5), (r * .84, w * .45)], rim, n=14, cap0=False, cap1=False); s.rings([s.ring((0, y, 0), q, q, 14) for q, y in ((r * .84, w * .45), (r * .84, -w * .45))], rim, cap0=False, cap1=False)
        s.lathe([(r * .965, -w * .62), (r, -w * .5), (r, w * .5), (r * .965, w * .62)], tyre, n=14, cap0=False, cap1=False)
        for k in range(spokes):
            a = k * math.tau / spokes; d = vec(math.cos(a), 0, math.sin(a))
            s.tube([d * r * .14, d * r * .5, d * r * .87], [w * .42, w * .30, w * .42], rim, n=4)
        s.lathe([(0, -w * 1.3), (r * .13, -w * 1.2), (r * .19, -w * .5), (r * .19, w * .5), (r * .13, w * 1.2), (0, w * 1.3)], hub, n=8)


def hoop(s, y, r, h=.06, mat='iron', n=11):
    s.belt((0, y, 0), r, r, h, .018, mat, n=n)


def barrel(s, h=1.05, r=.40, mat='woody', top='end'):
    st = dict(shape=lambda a, p: p * (1 + .012 * math.cos(a * 11)))
    s.loft([((0, 0, 0), r * .80, r * .80, st), ((0, h * .25, 0), r * .955, r * .955, st), ((0, h * .5, 0), r, r, st), ((0, h * .75, 0), r * .955, r * .955, st), ((0, h, 0), r * .80, r * .80, st), ((0, h, 0), r * .70, r * .70), ((0, h - .05, 0), r * .68, r * .68)], mat, n=11, cap1=top)
    for t in (.10, .30, .70, .90):
        hoop(s, h * t, r * curve([(0, .80), (.25, .955), (.5, 1), (.75, .955), (1, .80)], t) + .004, .05)


# ------------------------------------------------------------------ barrels, crates and sacks
@prop(S, 64)
def Barrel(s):
    stuff(s); barrel(s)
    s.box((0, 1.012, 0), (.46, .02, .08), 'dkwood', bevel=.005); s.blob((.12, 1.02, .12), .035, 'dkwood', n=6, k=3)


@prop(S, 64)
def BarrelRain(s):
    """Open, brim-full, a dipper hung on its side."""
    stuff(s); barrel(s, top='water')
    s.tube(bend([(.38, .55, .12), (.43, .85, .14), (.34, 1.10, .10), (.26, 1.07, .06)], 5), .016, 'iron', n=4); s.lathe([(0, .50), (.07, .50), (.08, .60)], 'iron', n=7, cap1='dark') if False else s.blob((.42, .50, .14), (.075, .07, .075), 'iron', n=7, k=3)


@prop(S, 64)
def BarrelGlow(s):
    """Something in it glows, and has boiled over."""
    stuff(s); barrel(s, top='glow')
    for a, l in ((.4, .5), (1.3, .28), (2.9, .38), (4.4, .22)):
        d = vec(math.cos(a), 0, math.sin(a))
        s.tube([d * .30 + [0, 1.03, 0], d * .365 + [0, 1.02, 0], d * .40 + [0, 1.0 - l * .6, 0], d * .40 + [0, 1.0 - l, 0]], [.04, .06, .045, .055], 'glow', n=5)
    s.blob((.05, 1.03, .06), (.12, .07, .12), 'glow', n=7, k=3)


@prop(S, 64)
def StandingCrate(s):
    """An upturned crate to stand on, 0.45 m tall, 0.9 across."""
    stuff(s)
    s.box((0, .215, 0), (.82, .37, .82), 'plank', bevel=.01)
    for x in (-1, 1):
        for z in (-1, 1):
            s.box((x * .41, .205, z * .41), (.12, .41, .12), 'woody', bevel=.018)
    for q in (0, 90):
        for t in (-1, 1):
            with s.at((0, 0, 0), (0, q, 0)):
                s.box((0, .10, t * .43), (.84, .10, .05), 'woodx', bevel=.012); s.box((0, .31, t * .43), (.84, .08, .05), 'woodx', bevel=.012)
    for k in range(4):
        s.box((0, .425, -.345 + .23 * k), (.96, .055, .215), 'woodx', bevel=.014, rot=(0, (-1) ** k * 1.2, 0))


@prop(S, 64, n=2)
def Crate(s, i):
    """A metre cube: 0 cross-braced, 1 slatted with straw poking out."""
    stuff(s)
    s.box((0, .49, 0), (.86, .86, .86), 'plank' if i == 0 else 'dark', bevel=.01)
    for x in (-1, 1):
        for z in (-1, 1):
            s.box((x * .44, .5, z * .44), (.12, 1.0, .12), 'woody', bevel=.02)
    for q in range(4):
        with s.at((0, 0, 0), (0, q * 90, 0)):
            if i == 0:
                s.box((0, .5, .44), (1.10, .11, .05), 'woodx', rot=(0, 0, 44 if q % 2 else -44), bevel=.012)
            else:
                for y in (.28, .5, .72):
                    s.box((0, y, .43), (.84, .13, .05), 'woodx', rot=(0, 0, 1.5 * (-1) ** q), bevel=.012)
                for x in (-.22, .16):
                    s.spike((x, .61, .42), (x + .1, .58, .60), .035, 'straw', n=4, steps=1)
            s.box((0, .055, .445), (.84, .11, .07), 'woodx', bevel=.014); s.box((0, .945, .445), (.84, .11, .07), 'woodx', bevel=.014)
    for k in range(4):
        s.box((0, .985, -.33 + .22 * k), (.86, .05, .20), 'woodx', bevel=.012)
    if i == 0:
        s.belt((0, .5, 0), .505, .505, .05, .01, 'iron', n=4) if False else None


@prop(S, 64, n=2)
def Sacks(s, i):
    """0 two slumped side by side, 1 three in a heap, one open."""
    stuff(s)
    s.paint('grain', 'straw', C(.96, .82, .46))

    def sack(c, yaw, k=1.0, tied=True):
        with s.at(c, (0, yaw, 0), k):
            s.tube(bend([(0, .0, 0), (.0, .14, 0), (.02, .34, 0), (0, .52, .01)], 5), [.20, .30, .31, .27, .17, .07], 'sack', n=9, flat=(1.15, .92), up=(1, 0, 0))
            if tied:
                s.tube([(0, .50, .01), (.02, .58, .02), (.05, .68, .04)], [.06, .06, .13], 'sack', n=7); s.belt((.005, .53, .01), .07, .07, .04, .012, 'rope', n=7)
            else:
                s.lathe([(.20, .42), (.25, .50), (.21, .52)], 'sack', n=9, cap1='grain'); s.blob((0, .50, 0), (.18, .08, .17), 'grain', n=8, k=3)
    if i == 0:
        sack((-.30, 0, 0), 10); sack((.32, 0, .04), -20, .92)
    else:
        sack((-.34, 0, -.04), 0); sack((.34, 0, -.02), 30, .95, False)
        with s.at((0, .47, .02), (72, 100, 0)):
            s.tube([(0, -.30, 0), (0, -.18, 0), (0, .10, 0), (0, .28, 0), (0, .34, 0), (0, .44, 0)], [.10, .24, .27, .14, .06, .12], 'sack', n=8, flat=(1.1, .85))


@prop(S, 48, n=3)
def Jar(s, i):
    """About a metre tall (scaled): 0 a two-lugged jar, 1 a round-bellied pot with a lid, 2 a tall amphora leaning in its ring."""
    stuff(s)
    if i == 0:
        s.lathe([(.17, 0), (.20, .03), (.36, .36), (.37, .56), (.26, .78), (.17, .86), (.18, .93), (.25, 1.0), (.20, .99)], 'potg', n=11, cap1='dark')
        for x in (-1, 1):
            s.tube(bend([(x * .30, .72, 0), (x * .44, .80, 0), (x * .36, .94, 0), (x * .20, .93, 0)], 4), .032, 'potg', n=5)
        s.belt((0, .52, 0), .385, .385, .05, .008, 'potg', n=11)
    elif i == 1:
        s.lathe([(.22, 0), (.25, .03), (.40, .24), (.42, .44), (.30, .66), (.24, .70)], 'potg', n=11); s.lathe([(.28, .69), (.30, .73), (.18, .82), (.05, .85), (.05, .90), (.09, .95), (0, .99)], 'potg', n=11)
    else:
        s.ringtube((0, .07, 0), .27, .06, 'iron', n=10, k=5, rot=(90, 0, 0))
        with s.at((0, .02, 0), (6, 0, 9)):
            s.lathe([(.04, 0), (.18, .18), (.28, .42), (.26, .62), (.12, .80), (.10, .92), (.17, 1.0), (.13, .99)], 'potg', n=10, cap1='dark')
            for x in (-1, 1):
                s.tube(bend([(x * .24, .62, 0), (x * .28, .82, 0), (x * .10, .92, 0)], 4), .026, 'potg', n=4)


@prop(S, 64, n=5)
def Basket(s, i):
    """A woven basket heaped with 0 fish, 1 apples, 2 coal, 3 ore, 4 peppers. 0.8 m across."""
    stuff(s)
    s.paint('wick', 'wicker', C(.80, .60, .32)); s.paint('fish', 'scales', C(.62, .74, .82), belly=C(.96, .97, .98), freq=20.0); s.paint('apple', 'plain', C(.86, .18, .14)); s.paint('green', 'leaf', C(.32, .60, .24), color2=C(.6, .8, .4)); s.paint('pepper', 'plain', C(.92, .22, .10)); s.paint('ore', 'gem', C(1, .78, .30), glow=.3)
    s.lathe([(.28, 0), (.31, .03), (.37, .22), (.40, .38), (.42, .44), (.36, .42)], 'wick', n=12, cap1='dark'); s.ringtube((0, .43, 0), .39, .035, 'wick', n=12, k=5, rot=(90, 0, 0))
    for x in (-1, 1):
        s.tube(bend([(x * .40, .36, -.10), (x * .52, .48, 0), (x * .40, .36, .10)], 4), .025, 'wick', n=4)
    r = rnd(s)
    if i == 0:
        for k in range(5):
            with s.at((.10 * math.cos(k * 2.4), .46 + .045 * k, .10 * math.sin(k * 2.4)), (0, 40 + 67 * k, 10 * (-1) ** k)):
                s.tube([(-.32, 0, 0), (-.18, .01, 0), (.05, .02, 0), (.20, .01, 0), (.26, 0, 0)], [.03, .085, .10, .035, .02], 'fish', n=7, flat=(.55, 1), up=(0, 1, 0)); s.slab([(0, 0), (.13, .10), (.09, 0), (.13, -.10)], .015, 'fish', c=(.24, 0, 0)); s.blob((-.25, .03, .05), .016, 'dark', n=4, k=2)
    elif i in (1, 2, 3):
        for k in range(11):
            a = k * 2.4; q = .27 * math.sqrt(k / 11); p = (math.cos(a) * q, .44 + .20 * (1 - (q / .27) ** 2) * .9, math.sin(a) * q)
            if i == 1:
                s.blob(p, (.10, .09, .10), 'apple', n=7, k=4); s.tube([np.array(p) + [0, .08, 0], np.array(p) + [.02, .13, 0]], .012, 'dkwood', n=3)
            else:
                s.blob(p, (.11, .10, .10), 'coal' if i == 2 or k % 2 else 'ore', n=6, k=3, power=2.8, crease=20, rot=(k * 40, k * 70, 0))
    else:
        for k in range(12):
            a = k * 2.4; q = .27 * math.sqrt(k / 12); p = vec(math.cos(a) * q, .46 + .16 * (1 - (q / .27) ** 2), math.sin(a) * q); d = vec(math.cos(a + 1.3), .15, math.sin(a + 1.3))
            s.tube([p - d * .09, p, p + d * .10, p + d * .17 + [0, .03, 0]], [.03, .055, .035, .003], 'pepper', n=5); s.tube([p - d * .13, p - d * .08], [.010, .028], 'green', n=4)


@prop(S, 64, n=2)
def Pumpkins(s, i):
    stuff(s)
    s.paint('pump', 'cloth', C(.95, .50, .12), stripes=C(.80, .36, .08), stripe_n=9, brush=.2); s.paint('vine', 'leaf', C(.36, .56, .22), color2=C(.62, .76, .34))
    for x, z, r in (((-.14, 0, .34), (.34, .16, .22), (.10, .36, .16)), ((0, 0, .30), (.42, -.08, .28), (-.36, .14, .20), (.14, .34, .14)))[i]:
        with s.at((x, 0, z), (0, x * 200, 5)):
            s.loft([((0, .04 * r, 0), r * .5, r * .5), ((0, .30 * r, 0), r * .96, r * .96, dict(shape=lambda a, p: p * (1 - .10 * abs(math.cos(a * 4.5))))), ((0, .75 * r, 0), r, r, dict(shape=lambda a, p: p * (1 - .10 * abs(math.cos(a * 4.5))))), ((0, 1.25 * r, 0), r * .72, r * .72, dict(shape=lambda a, p: p * (1 - .10 * abs(math.cos(a * 4.5))))), ((0, 1.36 * r, 0), r * .2, r * .2)], 'pump', n=18)
            s.tube(bend([(0, 1.32 * r, 0), (.02, 1.62 * r, 0), (.16 * r + .04, 1.80 * r, .02)], 3), [.13 * r + .01, .09 * r, .08 * r, .07 * r], 'vine', n=5)
    P = bend([(-.14, .44, 0), (.10, .30, .24), (.30, .06, .42), (.62, .03, .30)], 6)
    s.tube(P, .014, 'vine', n=3)
    for k in (2, 4, 6):
        card(s, [(0, 0), (.10, .05), (.13, .16), (0, .22), (-.13, .16), (-.10, .05)], 'vine', at=P[k], rot=(60, 70 * k, 0))


# ------------------------------------------------------------------ hay, logs, coal
@prop(S, 64)
def Hay(s):
    """A round bale on its side and a loose heap with a fork in it: 2.2 m of wall."""
    stuff(s)
    s.paint('roll', 'straw', C(.88, .70, .32), grain='x')
    with s.at((-.52, .55, 0), (0, 0, 90)):
        s.lathe([(.34, -.50), (.52, -.49), (.55, -.40), (.55, .40), (.52, .49), (.34, .50)], 'roll', n=13, cap0='straw', cap1='straw'); [s.belt((0, y, 0), .56, .56, .035, .008, 'rope', n=13) for y in (-.22, .22)]
        P = [vec(math.cos(k * .9) * (.44 - .045 * k), .505, math.sin(k * .9) * (.44 - .045 * k)) for k in range(9)]
        s.tube(P, .02, 'rope', n=3)
    s.blob((.62, 0, 0), (.62, .60, .50), 'straw', n=10, k=5, shape=lambda p: np.array([p[0], max(p[1], 0) * (1 + .1 * math.sin(p[0] * 12)), p[2]]))
    for k in range(10):
        a = k * .63; d = vec(math.cos(a), 0, math.sin(a))
        s.spike(vec(.62, .06, 0) + d * [.52, 0, .42], vec(.62, .02, 0) + d * [.80, 0, .64], .05, 'straw', n=4, steps=1)
    s.tube([(.70, .42, .08), (.92, 1.50, .02)], .024, 'wood', n=5)
    for q in (-1, 0, 1):
        s.tube([(.70 + q * .07, .52, .08), (.66 + q * .08, .25, .12)], .012, 'iron', n=3)


@prop(S, 48)
def HayLoad(s):
    stuff(s)
    s.blob((0, 0, 0), (.46, .55, .72), 'straw', n=10, k=5, shape=lambda p: np.array([p[0] * (1 + .1 * math.sin(p[2] * 9)), max(p[1], 0), p[2]]))
    for k in range(9):
        a = k * .7; s.spike((math.cos(a) * .40, .08, math.sin(a) * .62), (math.cos(a) * .58, -.06, math.sin(a) * .84), .05, 'straw', n=4, steps=1)


@prop(S, 64)
def Woodpile(s):
    """Split logs stacked between two stakes: 1.5 m of wall."""
    stuff(s)
    s.paint('bark', 'wood', C(.42, .28, .18), grain='z')
    r = rnd(s)
    for row, n in enumerate((4, 5, 4, 3)):
        for k in range(n):
            x = (k - (n - 1) / 2) * .32; y = .165 + row * .27; q = r.uniform(.135, .165); ln = r.uniform(.40, .50)
            with s.at((x, y, r.uniform(-.04, .04)), euler(0, r.uniform(-4, 4), r.uniform(0, 90))):
                if (k + row) % 3:
                    s.rings([s.ring((0, 0, 0), q, q, 7, tilt=(90, 0, 0)) + [0, 0, z] for z in (-ln, ln)], 'bark', cap0='end', cap1='end')
                else:           # a split one
                    ring = [(-q, -q * .6), (q, -q * .6), (q * .1, q)]
                    s.rings([[(a, b, z) for a, b in ring] for z in (-ln, ln)], 'end', cap0='end', cap1='end')
    for x in (-.86, .86):
        s.tube([(x, 0, .30), (x * 1.02, 1.28, .26)], [.045, .035], 'woody', n=5)


@prop(S, 48, n=2)
def CoalHeap(s, i):
    """0 on the ground with embers, 1 a cart's load (no embers). 1.5 m across."""
    stuff(s)
    s.blob((0, 0, 0), (.72, .62, .58), 'coal', n=10, k=5, power=2.2, crease=18, shape=lambda p: np.array([p[0], max(p[1], 0) * (1 + .18 * math.sin(p[0] * 13) * math.cos(p[2] * 11)), p[2]]))
    for k in range(9):
        a = k * 2.4; q = .30 + .055 * k
        s.blob((math.cos(a) * q, .46 - .05 * k, math.sin(a) * q * .8), (.13, .11, .12), 'coal', n=6, k=3, power=2.8, crease=18, rot=(k * 30, k * 50, 0))
    if i == 0:
        for k in range(5):
            a = k * 2.4 + 1; s.blob((math.cos(a) * .34, .40 - .05 * k, math.sin(a) * .30), .075, 'ember', n=6, k=3, crease=20)
        s.tube([(.40, .30, .36), (.74, 1.05, .52)], .022, 'wood', n=5); s.slab([(-.12, 0), (.12, 0), (.10, -.26), (-.10, -.26)], .02, 'iron', c=(.40, .32, .36), rot=(20, 40, -14), bulge=.02)


# ------------------------------------------------------------------ carts, wells, ovens
@prop(S, 96)
def Cart(s):
    """A handcart along x: bed 1.7 m long, its top at y .67, wheels on z +-.56, shafts resting on the ground towards +x. Origin under the bed."""
    stuff(s)
    s.box((0, .62, 0), (1.72, .09, .92), 'plank', bevel=.02)
    for z in (-1, 1):
        for k, y in enumerate((.76, .92)):
            s.box((-.02, y, z * (.46 + .03 * k)), (1.66, .13, .05), 'woodx', rot=(z * -10, 0, .8 * z), bevel=.014)
        for x in (-.72, 0, .70):
            s.box((x, .80, z * .50), (.08, .42, .06), 'woody', rot=(z * -10, 0, 0), bevel=.014)
        s.tube(bend([(-.55, .55, z * .36), (.7, .55, z * .36), (1.45, .36, z * .34), (2.05, .05, z * .33)], 5), [.05, .05, .045, .04, .038, .035], 'wood', n=5); wheel(s, (0, .50, z * .60), .48, 'z', 8)
    for x in (-.86,):
        s.box((x, .82, 0), (.05, .32, .92), 'plank', rot=(0, 0, 8), bevel=.014)
    s.tube([(0, .50, -.66), (0, .50, .66)], .045, 'iron', n=6); s.tube([(1.62, .30, -.34), (1.62, .30, .34)], .03, 'wood', n=5)


@prop(S, 128)
def Well(s):
    """A stone well with a shingled hood on crooked posts, a windlass and a bucket: 1.9 m across, 3.3 m tall."""
    stuff(s)
    s.paint('wall', 'masonry', C(.62, .60, .60), size=(10, .21), color2=C(.72, .70, .66)); s.paint('roof', 'tiles', C(.96, .96, .96), slot='Roof', size=(9, 5))
    s.lathe([(.98, 0), (1.02, .06), (.93, .14), (.90, .74)], 'wall', n=14, cap1=False)
    for k in range(12):
        a = k * math.tau / 12
        with s.at((math.sin(a) * .84, .82, math.cos(a) * .84), (0, math.degrees(a), 0)):
            s.box((0, 0, 0), (.44, .17 + .02 * (k % 3), .34), 'stone', bevel=.045, rot=(0, 0, 2 * (-1) ** k))
    s.lathe([(0, .60), (.72, .60)], 'water', n=12, cap0=False, cap1=False) if False else s.blob((0, .55, 0), (.72, .06, .72), 'water', n=12, k=2)
    for x in (-1, 1):
        s.tube(bend([(x * .92, .70, 0), (x * 1.0, 1.5, .02), (x * .90, 2.45, 0)], 4), [.085, .08, .075, .07, .07], 'wood', n=6); s.tube([(x * .95, 1.95, 0), (x * .62, 2.42, 0)], .045, 'wood', n=5)
    s.tube([(-.98, 1.72, 0), (.98, 1.72, 0)], .075, 'woodx', n=8); s.tube([(1.0, 1.72, 0), (1.12, 1.72, 0), (1.12, 1.45, .10), (1.28, 1.45, .10)], .028, 'iron', n=5)
    for k in range(4):
        s.ringtube((-.14 + .075 * k, 1.72, 0), .085, .02, 'rope', n=8, k=4, rot=(0, 90, 0))
    s.tube([(.10, 1.64, .07), (.10, 1.18, .07)], .014, 'rope', n=3)
    with s.at((.10, .86, .07)):
        s.lathe([(.12, 0), (.17, .26), (.15, .26)], 'woody', n=9, cap1='water'); hoop(s, .06, .138, .03, n=9); hoop(s, .21, .165, .03, n=9); s.tube(bend([(-.165, .24, 0), (0, .42, 0), (.165, .24, 0)], 4), .010, 'iron', n=3)
    for z in (-1, 1):              # the hood, its ridge sagging
        s.sheet(lambda u, v, z=z: vec((u - .5) * 2.5, 2.98 - .92 * v - .12 * math.sin(u * math.pi) * (1 - v), z * (.02 + 1.02 * v)), 5, 3, .07, 'roof', edge='woodx')
    s.tube(bend([(-1.36, 3.05, 0), (0, 2.92, 0), (1.36, 3.05, 0)], 4), .06, 'woodx', n=6)
    for x in (-1, 1):
        s.slab([(-.72, 0), (.72, 0), (0, .70)], .05, 'plank', c=(x * 1.0, 2.24, 0), rot=(0, 90, 0))


@prop(S, 96)
def Oven(s):
    """A beehive oven of clay with a brick mouth, its flue and a peel leaning on it: 2.2 m across, 2.1 m tall."""
    stuff(s)
    s.paint('clay', 'stone', C(.84, .54, .36), crack=4, moss=None) if False else s.paint('clay', 'stone', C(.84, .54, .36), crack=4); s.paint('brick', 'masonry', C(.66, .34, .24), size=(12, .12), color2=C(.76, .46, .32)); s.paint('soot', 'plain', C(.16, .11, .10))
    s.lathe([(1.08, 0), (1.12, .05), (1.10, .24), (1.04, .27)], 'brick', n=14, cap1=False); s.blob((0, .26, -.02), (1.02, 1.32, 1.00), 'clay', n=13, k=7, shape=lambda p: np.array([p[0] * (1 + .04 * math.sin(p[1] * 6)), max(p[1], 0), p[2]]))
    for k in range(9):             # the arch of its mouth
        a = math.radians(180 - 22.5 * k)
        s.box((math.cos(a) * .46, .42 + math.sin(a) * .46, .98), (.20, .20, .34), 'brick', rot=(0, 0, math.degrees(a) - 90), bevel=.03)
    for x in (-1, 1):
        s.box((x * .46, .28, .98), (.20, .32, .34), 'brick', bevel=.03)
    s.slab([(-.38, 0), (.38, 0), (.38, .30), (.27, .56), (0, .68), (-.27, .56), (-.38, .30)], .05, 'soot', c=(0, .20, 1.02)); s.slab([(-.28, 0), (.28, 0), (.20, .18), (.08, .10), (0, .30), (-.10, .12), (-.22, .20)], .05, 'ember', c=(0, .22, 1.05)); s.box((0, .16, 1.24), (.84, .10, .34), 'stone', bevel=.03)
    s.tube(bend([(0, 1.40, -.30), (.02, 1.75, -.34), (0, 2.0, -.32)], 3), [.24, .19, .18, .22], 'clay', n=9, cap1='soot')
    s.tube([(1.02, .02, .62), (.80, 1.70, .34)], .024, 'wood', n=5); s.slab([(-.15, 0), (.15, 0), (.17, .30), (0, .38), (-.17, .30)], .025, 'woody', c=(.80, 1.66, .34), rot=(-10, 20, 8))


@prop(S, 64)
def Brazier(s):
    """An iron cage of coals on three bowed legs, burning: 0.8 m across, 1.5 m to the flame's tip."""
    stuff(s)
    for k in range(3):
        a = k * 2.094; d = vec(math.sin(a), 0, math.cos(a))
        s.tube(bend([d * .40, d * .20 + [0, .30, 0], d * .26 + [0, .66, 0], d * .40 + [0, .92, 0]], 5), [.045, .03, .028, .028, .03, .035], 'iron', n=5); s.blob(d * .40 + [0, .03, 0], .055, 'iron', n=6, k=3)
    s.ringtube((0, .34, 0), .19, .02, 'iron', n=9, k=4, rot=(90, 0, 0)); s.lathe([(.06, .60), (.24, .66), (.37, .84), (.41, .98), (.36, .96)], 'iron', n=10, cap1='coal')
    for k in range(10):
        a = k * .628; s.spike((math.sin(a) * .39, .96, math.cos(a) * .39), (math.sin(a) * .45, 1.12, math.cos(a) * .45), .035, 'iron', n=4, steps=1)
    for k in range(6):
        a = k * 2.4; s.blob((math.cos(a) * .18, .98, math.sin(a) * .18), .10, 'coal' if k % 2 else 'ember', n=6, k=3, crease=20)
    fire(s, (0, .98, 0), .24, .56)


# ------------------------------------------------------------------ lamps
@prop(S, 48)
def GlobeLamp(s):
    """A crooked little lamp-post 1.2 m tall: a globe in a claw under a cap."""
    stuff(s)
    s.lathe([(.19, 0), (.20, .04), (.10, .10), (.06, .18)], 'iron', n=9); s.tube(bend([(0, .15, 0), (.05, .50, 0), (-.03, .80, 0), (0, 1.0, 0)], 5), [.055, .045, .04, .038, .036, .045], 'iron', n=6)
    for k in range(4):
        a = k * 1.571 + .4; d = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([d * .03 + [0, .98, 0], d * .19 + [0, 1.04, 0], d * .185 + [0, 1.22, 0], d * .10 + [0, 1.34, 0]], 4), .018, 'iron', n=4)
    s.blob((0, 1.17, 0), .155, 'globe', n=9, k=6); s.lathe([(.20, 1.30), (.17, 1.34), (.06, 1.43), (.04, 1.50), (0, 1.53)], 'iron', n=8)


@prop(S, 48, ground=None)
def WallLantern(s):
    """On a scrolled bracket: the arm at y 0 on the wall (z 0), the lantern hanging 0.42 out."""
    stuff(s)
    s.slab([(-.06, -.22), (.06, -.22), (.09, .06), (0, .16), (-.09, .06)], .035, 'iron', c=(0, 0, .015)); s.tube(bend([(0, -.16, .02), (0, .10, .16), (0, .14, .34), (0, .06, .46), (0, .0, .42)], 7), [.024, .022, .02, .02, .018, .016, .014, .010], 'iron', n=5); s.tube(bend([(0, .02, .02), (0, .0, .18), (0, .10, .26)], 3), .014, 'iron', n=4)
    with s.at((0, -.22, .42)):
        s.lathe([(.15, .12), (.17, .14), (.05, .24), (.02, .26)], 'iron', n=6, cap0='iron'); s.lathe([(.09, -.16), (.125, -.10), (.135, .08), (.11, .12)], 'globe', n=6); s.lathe([(.02, -.24), (.05, -.21), (.12, -.17), (.11, -.14)], 'iron', n=6)
        for k in range(6):
            a = (k + 0) * math.tau / 6; d = vec(math.sin(a), 0, -math.cos(a)); s.tube([d * .11 + [0, -.15, 0], d * .145 + [0, .12, 0]], .012, 'iron', n=3)


@prop(S, 48, n=2)
def Candles(s, i):
    """A huddle of candles in their own wax, 0.7 m across, burning in the slot's colour."""
    stuff(s)
    s.blob((0, .0, 0), (.30, .035, .24), 'wax', n=10, k=3, shape=lambda p: p * (1 + .2 * math.sin(p[0] * 20)))
    for k in range(5 + i):
        a = k * 2.4 + i; q = .19 * math.sqrt(k / 5); h = (.44, .26, .34, .16, .22, .12)[k]; p = vec(math.cos(a) * q, 0, math.sin(a) * q)
        s.tube([p, p + [0, h * .5, 0], p + [.01, h, 0]], [.062, .046, .05], 'wax', n=7); s.tube([p + [.045, h, 0], p + [.052, h * .6, 0]], [.018, .024], 'wax', n=4); s.tube([p + [.01, h, 0], p + [.012, h + .03, 0]], .007, 'dark', n=3)
        s.tube([p + [.01, h + .015, 0], p + [.01, h + .05, 0], p + [.015, h + .13, 0]], [.012, .028, .002], 'flame', n=5)


# ------------------------------------------------------------------ the docks
@prop(S, 48)
def RopeCoil(s):
    """A fat coil a metre across with its end thrown over."""
    stuff(s)
    P = [vec(math.cos(k * .62) * (.40 - .035 * (k // 10)), .07 + .0135 * k, math.sin(k * .62) * (.40 - .035 * (k // 10))) for k in range(31)] + [vec(.30, .50, .16), vec(.52, .40, .30), vec(.58, .10, .38), vec(.80, .06, .46)]
    s.tube(P, .068, 'rope', n=6); s.tube([P[-1], P[-1] + [.10, .0, .04]], [.075, .09], 'sack', n=6)


@prop(S, 64)
def Floats(s):
    """Net floats in a heap, netted together."""
    stuff(s)
    r = rnd(s)
    for k, (x, y, z, q) in enumerate(((-.36, .20, 0, .21), (.10, .22, .06, .23), (.50, .17, -.04, .18), (-.14, .52, .0, .19), (.28, .50, .04, .17), (-.60, .13, .22, .13))):
        with s.at((x, y, z), euler(*(r.uniform(-30, 30, 3)))):
            s.blob((0, 0, 0), (q, q * 1.12, q), 'paint', n=9, k=6); s.belt((0, 0, 0), q * 1.01, q * 1.01, q * .34, .010, 'wax', n=9); s.lathe([(q * .20, q * 1.05), (q * .24, q * 1.22), (q * .10, q * 1.24)], 'dkwood', n=6)
    for a in (-1, 1):
        s.tube(bend([(-.62, .10, .18 * a), (-.2, .70, .20 * a), (.3, .66, .16 * a), (.66, .08, .16 * a)], 7), .016, 'rope', n=3)


@prop(S, 64, ground=None)
def Buoy(s):
    """Afloat at y 0: a cone-shouldered marker with a cage and a lamp, 1.6 m above the water."""
    stuff(s)
    s.lathe([(.10, -.42), (.36, -.30), (.50, -.05), (.50, .06), (.34, .30), (.12, .46)], 'paint', n=11); s.belt((0, .02, 0), .51, .51, .10, .035, 'dark', n=11); s.belt((0, .27, 0), .36, .36, .10, .008, 'wax', n=11)
    for k in range(4):
        a = k * 1.571; d = vec(math.sin(a), 0, math.cos(a)); s.tube([d * .12 + [0, .44, 0], d * .07 + [0, 1.20, 0]], .018, 'iron', n=4)
    s.ringtube((0, .82, 0), .10, .014, 'iron', n=8, k=3, rot=(90, 0, 0)); s.blob((0, 1.28, 0), .09, 'globe', n=7, k=4); s.lathe([(.10, 1.34), (.03, 1.44), (0, 1.46)], 'iron', n=7); card(s, [(0, 0), (.36, -.05), (.30, .08), (.38, .20), (0, .22)], 'paint', at=(.02, 1.44, 0))
    s.tube([(0, 1.36, 0), (0, 1.70, 0)], .014, 'iron', n=4)


@prop(S, 96)
def Boat(s):
    """A rowing boat hauled out, keel up, on two chocks: 3.2 m along x."""
    stuff(s)
    s.paint('hull', 'wood', C(.60, .42, .26), grain='x', planks=6)
    rs = []
    for x, w, h in ((-1.62, .10, .52), (-1.35, .42, .70), (-.7, .62, .82), (.1, .66, .84), (.8, .56, .78), (1.35, .26, .66), (1.66, .03, .50)):
        rs.append([(x, .14, -w), (x, .14 + h * .42, -w * .94), (x, .14 + h * .80, -w * .60), (x, .14 + h, 0), (x, .14 + h * .80, w * .60), (x, .14 + h * .42, w * .94), (x, .14, w)])
    s.rings(rs, 'hull', closed=True); s.tube(bend([(-1.60, .70, 0), (-.7, 1.0, 0), (.4, 1.02, 0), (1.40, .82, 0), (1.72, .50, 0)], 7), .05, 'dkwood', n=5)
    for z in (-1, 1):
        s.tube(bend([(-1.66, .16, z * .10), (-1.0, .16, z * .60), (.1, .16, z * .69), (1.0, .16, z * .52), (1.70, .17, z * .03)], 8), .045, 'paint', n=5)
    for x in (-.85, .80):
        s.box((x, .07, 0), (.18, .14, 1.36), 'wood', bevel=.03)
    s.tube([(-1.1, .04, .82), (1.0, .06, .90)], .028, 'wood', n=5); s.slab([(-.09, -.30), (.09, -.30), (.07, .30), (-.07, .30)], .03, 'woody', c=(1.2, .06, .91), rot=(90, 90, 0))


@prop(S, 48, ground=None)
def LifeRing(s):
    """Flat on the wall, a metre across: a cork ring lashed at four places, on a peg."""
    stuff(s)
    s.ringtube((0, 0, .09), .36, .095, 'paint', n=14, k=6)
    for k in range(4):
        a = k * 1.571 + .785; s.blob((math.sin(a) * .36, math.cos(a) * .36, .09), (.075, .115, .115), 'wax', n=7, k=3, rot=(0, 0, -math.degrees(a) + 90))
    s.tube(bend([(math.sin(a) * .49, math.cos(a) * .49, .09) for a in np.linspace(0, math.tau, 9)], 16), .014, 'rope', n=3); s.tube([(0, .30, 0), (0, .30, .16), (0, .36, .18)], .03, 'iron', n=5)


@prop(S, 64, ground=None)
def NetFloats(s):
    """A net swagged on a wall between two pegs 2.2 m apart, hung with floats. Pegs at y 0."""
    stuff(s)
    P = lambda u, v: vec((u - .5) * 2.2, -.55 * math.sin(u * math.pi) - v * (.55 + .25 * math.sin(u * math.pi)), .05 + .06 * math.sin(v * 3))
    for v in (0, .5, 1):
        s.tube([P(u, v) for u in np.linspace(0, 1, 8)], .014 if v else .022, 'rope', n=3)
    for k in range(9):
        a, b = P(k / 9, 0), P(min(1, (k + 1.2) / 9), 1); s.tube([a, (a + b) / 2 + [0, 0, .02], b], .009, 'rope', n=3); a, b = P((k + 1) / 9, 0), P(max(0, (k - .2) / 9), 1); s.tube([a, (a + b) / 2 + [0, 0, .02], b], .009, 'rope', n=3)
    for k in range(5):
        s.blob(P((k + .5) / 5, 0) + [0, -.06, .08], (.11, .12, .11), 'paint', n=7, k=4)
    for x in (-1, 1):
        s.tube([(x * 1.1, 0, -.02), (x * 1.1, .02, .14)], [.04, .05], 'wood', n=5)


# ------------------------------------------------------------------ old stone
@prop(S, 64, n=2)
def Rubble(s, i):
    """Fallen stone, 1.8 m across: 0 a broken drum and blocks, 1 a toppled capital."""
    stuff(s)
    s.paint('flute', 'stone', C(.70, .68, .64), crack=6)
    if i == 0:
        with s.at((.30, .33, .05), euler(0, 24, 94)):
            s.loft([((0, y, 0), .33, .33, dict(shape=lambda a, p: p * (1 - .05 * abs(math.cos(a * 5))))) for y in (-.34, -.30, .26)] + [((0, .36, 0), .30, .26, dict(tilt=(10, 0, 8)))], 'flute', n=20)
    else:
        with s.at((.25, .30, 0), euler(14, 30, 158)):
            s.lathe([(.30, -.30), (.30, .0), (.36, .06), (.30, .12), (.42, .30)], 'flute', n=12); s.box((0, .38, 0), (.92, .16, .92), 'flute', bevel=.04)
            for k in range(4):
                a = k * 1.571 + .785; s.ringtube((math.sin(a) * .50, .22, math.cos(a) * .50), .10, .045, 'flute', n=8, k=4, rot=(0, math.degrees(a) + 90, 0))
    r = rnd(s)
    for k in range(6):
        a = k * 2.4 + i; q = .42 + .08 * k; b = r.uniform(.14, .30)
        s.box((math.cos(a) * q - .12, b * .42, math.sin(a) * q * .8), (b * 1.3, b, b * 1.1), 'stone', rot=tuple(r.uniform(-25, 25, 3) * [1, 5, 1]), bevel=b * .16)


@prop(S, 64)
def Ornament(s):
    """A ball cupped by stone leaves on a plinth: 1.4 m tall."""
    stuff(s)
    s.paint('ball', 'stone', C(.92, .92, .92), slot='Ball', crack=8)
    s.box((0, .07, 0), (.78, .14, .78), 'stone', bevel=.035); s.lathe([(.30, .14), (.33, .18), (.20, .28), (.17, .42), (.24, .54), (.33, .60)], 'stone', n=10)
    for k in range(6):
        with s.at((0, .56, 0), euler(0, k * 60, 0) @ euler(24, 0, 0)):
            s.slab([(-.08, 0), (.08, 0), (.14, .18), (0, .36), (-.14, .18)], .05, 'stone', c=(0, 0, .19), bulge=.02)
    s.blob((0, 1.0, 0), .36, 'ball', n=10, k=7)


@prop(S, 64)
def Birdbath(s):
    """A shell of water on a twisted stem, a stone bird drinking: 1.1 m across."""
    stuff(s)
    s.lathe([(.32, 0), (.34, .05), (.20, .12), (.13, .20)], 'stone', n=9); s.tube([(0, .16, 0), (0, .45, 0), (0, .80, 0)], [.12, .085, .13], 'stone', n=5, twist=160)
    rib = dict(shape=lambda a, p: p * (1 + .05 * math.cos(a * 9)))
    s.loft([((0, .78, 0), .14, .14), ((0, .86, 0), .40, .40, rib), ((0, 1.0, 0), .55, .55, rib), ((0, 1.05, 0), .56, .56, rib), ((0, 1.02, 0), .48, .48), ((0, .99, 0), .44, .44)], 'stone', n=18, cap1='water')
    s.tube(bend([(.34, 1.12, .20), (.44, 1.16, .26), (.55, 1.20, .34), (.70, 1.24, .42)], 4), [.05, .085, .09, .05, .012], 'stone', n=6); s.blob((.33, 1.13, .19), .055, 'stone', n=6, k=4); s.spike((.30, 1.12, .17), (.24, 1.06, .13), .02, 'stone', n=4, steps=1)


@prop(S, 64)
def Skep(s):
    """A coiled straw hive under a slate, on a three-legged stool."""
    stuff(s)
    s.paint('coil', 'rope', C(.90, .70, .34)); s.paint('slate', 'stone', C(.42, .44, .52))
    for k in range(3):
        a = k * 2.094 + .5; s.tube([(math.sin(a) * .34, 0, math.cos(a) * .34), (math.sin(a) * .22, .36, math.cos(a) * .22)], [.04, .045], 'wood', n=5)
    s.lathe([(.38, .36), (.40, .39), (.38, .43)], 'woodx', n=11)
    for k in range(7):
        r = (.31, .32, .315, .29, .245, .18, .10)[k]; s.ringtube((0, .475 + .085 * k, 0), r - .045, .052, 'coil', n=11, k=5, rot=(90, 0, 0))
    s.blob((0, .72, 0), (.23, .30, .23), 'straw', n=8, k=4); s.slab([(-.07, 0), (.07, 0), (.05, .11), (-.05, .11)], .05, 'dark', c=(0, .44, .31)); s.box((0, .425, .38), (.24, .02, .14), 'woodx'); s.box((.02, 1.10, 0), (.46, .05, .40), 'slate', rot=(4, 14, 8), bevel=.014)


@prop(S, 48, n=2)
def Headstone(s, i):
    """0 round-shouldered with a crescent, 1 a leaning, broken stele. The front is +Z."""
    stuff(s)
    s.paint('grave', 'stone', C(.56, .56, .62), crack=5, moss=C(.38, .48, .30))
    s.box((0, .05, 0), (.78, .12, .34), 'grave', bevel=.03)
    if i == 0:
        s.slab([(-.32, .06), (.32, .06), (.32, .58), (.26, .74), (.16, .78), (.12, .90), (0, .96), (-.12, .90), (-.16, .78), (-.26, .74), (-.32, .58)], .16, 'grave', bulge=.012); s.slab([(.13 * math.sin(a), .13 * math.cos(a)) for a in np.linspace(.6, 5.7, 8)] + [(-.02 + .075 * math.sin(a), .075 * math.cos(a)) for a in np.linspace(5.2, 1.0, 5)], .03, 'stone', c=(0, .60, .085))
        for y in (.24, .34):
            s.box((0, y, .085), (.36, .025, .02), 'dark')
    else:
        with s.at((0, .05, 0), (-5, 0, 7)):
            s.slab([(-.28, 0), (.28, 0), (.27, .72), (.12, .62), (.04, .80), (-.10, .74), (-.26, .92)], .17, 'grave', bulge=.012); s.slab([(-.10, .10), (.10, .10), (.10, .20), (.04, .20), (.04, .46), (-.04, .46), (-.04, .20), (-.10, .20)], .03, 'stone', c=(0, .10, .09))
        s.box((.44, .09, .20), (.26, .16, .15), 'grave', rot=(10, 30, 24), bevel=.03)


# ------------------------------------------------------------------ wheels, ore carts
@prop(S, 64)
def WagonWheel(s):
    """Leaning back on a wall at z 0."""
    stuff(s)
    with s.at((0, .54, .16), (-14, 0, 0)):
        wheel(s, (0, 0, 0), .56, 'z', 9, w=.085)
    s.spike((.40, 0, .30), (.52, .34, .34), .03, 'straw', n=4, steps=1)


@prop(S, 48, ground=None)
def WheelRing(s):
    """A wagon wheel hung flat on a wall, a metre across, a horseshoe on its hub."""
    stuff(s)
    wheel(s, (0, 0, .09), .50, 'z', 8, w=.06); s.tube(bend([(-.09, -.12, .17), (-.13, .02, .17), (0, .13, .17), (.13, .02, .17), (.09, -.12, .17)], 7), .025, 'steel', n=5)


@prop(S, 96)
def OreCart(s):
    """A dented ore tub on rails' wheels, heaped: 1.7 m along x."""
    stuff(s)
    s.paint('ore', 'gem', C(1, 1, 1), slot='Glow', glow=.4); s.paint('rockk', 'stone', C(.46, .42, .44), crack=6)
    R = lambda y, a, b: [(x * a, y, z * b) for x, z in ((-1, -.72), (-.86, -1), (.86, -1), (1, -.72), (1, .72), (.86, 1), (-.86, 1), (-1, .72))]
    s.rings([R(.30, .50, .34), R(.42, .62, .42), R(.98, .80, .54), R(1.04, .84, .58), R(1.04, .76, .50), R(.92, .74, .48)], 'rust', cap1='rockk')
    for x in (-.40, 0, .40):
        for z in (-1, 1):
            s.tube([(x * .9, .36, z * .42), (x * 1.15, 1.0, z * .575)], .028, 'iron', n=4)
    for z in (-1, 1):
        s.box((0, .30, z * .40), (1.30, .10, .09), 'dkwood', bevel=.02)
        for x in (-.44, .44):
            with s.at((x, .19, z * .47), (90, 0, 0)):
                s.lathe([(0, -.05), (.06, -.05), (.17, -.03), (.21, -.02), (.21, .02), (.15, .03), (.05, .06), (0, .07)], 'iron', n=10)
    for x in (-1, 1):
        s.ringtube((x * .86, .62, 0), .09, .02, 'iron', n=8, k=3, rot=(0, 90, 0))
    r = rnd(s)
    for k in range(12):
        a = k * 2.4; q = .16 * math.sqrt(k); s.blob((math.cos(a) * q * 1.2, 1.02 + .18 * (1 - k / 12), math.sin(a) * q * .75), r.uniform(.13, .20), 'rockk', n=6, k=3, power=2.8, crease=20, rot=tuple(r.uniform(0, 90, 3)))
    for k in range(5):
        a = k * 2.4 + 1; s.gem((math.cos(a) * .36, 1.18 - .02 * k, math.sin(a) * .24), .075, .24, 'ore', n=5, rot=(24 * math.sin(a), 0, -24 * math.cos(a)))


# ------------------------------------------------------------------ the undercity's leavings
@prop(S, 48, n=2)
def Drum(s, i):
    """An oil drum, 0.95 m: 0 lidded and dented, 1 open, full of glow."""
    stuff(s)
    d = dict(shape=lambda a, p: p * (1 - .10 * max(0, math.cos(a - .9)) ** 6))
    s.loft([((0, 0, 0), .30, .30), ((0, .02, 0), .325, .325), ((0, .05, 0), .31, .31), ((0, .30, 0), .31, .31, d), ((0, .32, 0), .335, .335, d), ((0, .35, 0), .31, .31, d), ((0, .60, 0), .31, .31, d), ((0, .62, 0), .335, .335), ((0, .65, 0), .31, .31), ((0, .91, 0), .31, .31), ((0, .95, 0), .33, .33), ((0, .95, 0), .29, .29), ((0, .92, 0), .28, .28)], 'paint', n=12, cap1='rust' if i == 0 else 'glow')
    if i == 0:
        s.lathe([(.06, .92), (.06, .96), (0, .965)], 'iron', n=7) if False else s.blob((.14, .935, .08), (.05, .03, .05), 'iron', n=7, k=3)
    else:
        for a, l in ((.5, .42), (2.6, .30), (4.2, .5)):
            q = vec(math.cos(a), 0, math.sin(a)); s.tube([q * .28 + [0, .95, 0], q * .335 + [0, .95, 0], q * .345 + [0, .94 - l, 0]], [.05, .06, .035], 'glow', n=5)
        s.blob((0, .93, 0), (.20, .06, .20), 'glow', n=8, k=3)
    s.slab([(-.11, -.10), (.11, -.10), (0, .12)], .012, 'dial', c=(0, .48, .315)); s.slab([(-.02, -.06), (.02, -.06), (.03, .05), (-.03, .05)], .016, 'dark', c=(0, .47, .32))


@prop(S, 96)
def Tank(s):
    """A riveted pressure tank on its side, piped and gauged: 2.6 m along x, front +Z."""
    stuff(s)
    s.paint('hull', 'metal', C(.60, .38, .26), rust=C(.42, .24, .16), rust_at=.5, rivets=(14, [.12, .5, .88]))
    with s.at((0, .72, 0), (0, 0, 90)):
        s.lathe([(0, -1.16), (.22, -1.13), (.40, -1.0), (.48, -.80), (.48, .80), (.40, 1.0), (.22, 1.13), (0, 1.16)], 'hull', n=13)
        for y in (-.52, .52):
            s.belt((0, y, 0), .49, .49, .10, .022, 'brass', n=13)
    for x in (-.56, .56):
        s.slab([(-.42, 0), (.42, 0), (.36, .16), (.28, .38), (-.28, .38), (-.36, .16)], .16, 'iron', c=(x, 0, 0), rot=(0, 90, 0), bulge=.0)
    s.tube(bend([(-.20, 1.16, 0), (-.20, 1.44, .02), (.30, 1.48, .02), (.34, 1.14, 0)], 7), .055, 'brass', n=7); dial(s, (.22, .80, .50), .15); valve(s, (-.34, .74, .50), .18)


def dial(s, c, r):
    """A round gauge facing +Z."""
    with s.at(c, (90, 0, 0)):
        s.lathe([(r * .8, -.03), (r, 0), (r, .045), (r * .84, .055)], 'brass', n=11, cap1='dial')
    a = .9
    s.box(np.array(c) + [math.sin(a) * r * .28, math.cos(a) * r * .28, .066], (r * .12, r * .72, .012), 'red', rot=(0, 0, -math.degrees(a)))
    for k in range(5):
        b = -1.6 + .8 * k; s.box(np.array(c) + [math.sin(b) * r * .64, math.cos(b) * r * .64, .062], (r * .06, r * .18, .008), 'dark', rot=(0, 0, -math.degrees(b)))


def valve(s, c, r):
    """A hand wheel on a stem out of a wall or a tank, facing +Z."""
    c = np.array(c, float)
    s.tube([c - [0, 0, .06], c + [0, 0, .12]], .03, 'brass', n=6); s.ringtube(c + [0, 0, .10], r, .024, 'red', n=11, k=4)
    for k in range(3):
        a = k * math.pi / 3; d = vec(math.cos(a), math.sin(a), 0) * r; s.tube([c + d + [0, 0, .10], c - d + [0, 0, .10]], .014, 'red', n=4)


@prop(S, 64)
def Vent(s):
    """A cowl of brass pipe out of the ground, its mouth to +Z, 1.4 m tall."""
    stuff(s)
    s.lathe([(.32, 0), (.33, .05), (.22, .08), (.20, .10)], 'iron', n=10); s.tube(bend([(0, .06, 0), (0, .62, -.02), (0, 1.02, 0), (0, 1.22, .16), (0, 1.20, .38)], 8), [.18, .175, .17, .17, .175, .185, .20, .23, .28], 'brass', n=10, cap1='dark'); s.ringtube((0, 1.20, .38), .27, .03, 'brass', n=11, k=4)
    for y in (.36, .74):
        s.belt((0, y, -.01), .18, .18, .06, .018, 'iron', n=10)
    for q in (-1, 0, 1):
        s.box((q * .12, 1.20, .37), (.025, .48 - .10 * abs(q), .02), 'iron')


def cog(s, c, r, w, rot, mat, teeth=9):
    pts = []
    for k in range(teeth):
        for da, q in ((-.30, .84), (-.20, 1.0), (.20, 1.0), (.30, .84)):
            a = (k + da) * math.tau / teeth; pts.append((math.sin(a) * r * q, math.cos(a) * r * q))
    with s.at(c, rot):
        s.slab(pts, w, mat); s.blob((0, 0, 0), (r * .30, r * .30, w * 1.1), 'iron', n=8, k=3)
        for k in range(5):
            a = k * math.tau / 5; s.blob((math.sin(a) * r * .55, math.cos(a) * r * .55, 0), (r * .14, r * .14, w * .56), 'dark', n=6, k=2)


@prop(S, 64, n=2)
def Gears(s, i):
    """Cogs dumped on each other, 1.4 m across."""
    stuff(s)
    if i == 0:
        cog(s, (-.20, .50, 0), .50, .11, (-14, 8, 10), 'brass', 10); cog(s, (.42, .30, .14), .32, .10, (-24, -20, 0), 'rust', 8); cog(s, (.10, .06, .44), .30, .09, (90, 0, 20), 'steel', 9)
    else:
        cog(s, (0, .07, 0), .56, .12, (90, 0, 0), 'rust', 11); cog(s, (.24, .40, -.06), .40, .10, (-30, 34, 0), 'brass', 9); cog(s, (-.38, .28, .22), .26, .09, (-50, -30, 0), 'steel', 8); s.tube([(-.5, .14, -.3), (.55, .62, -.16)], .045, 'iron', n=6)


@prop(S, 64)
def Spool(s):
    """A cable drum on its cheeks, its cable run off along the ground: 1.1 m across, its axle along x."""
    stuff(s)
    s.paint('cable', 'rope', C(.22, .21, .27))
    with s.at((0, .56, 0), (0, 0, 90)):
        for y in (-1, 1):
            s.lathe([(.12, y * .34), (.55, y * .34), (.56, y * .37), (.55, y * .43), (.12, y * .43)] if y > 0 else [(.12, -.43), (.55, -.43), (.56, -.37), (.55, -.34), (.12, -.34)], 'woodx', n=13); s.belt((0, y * .385, 0), .56, .56, .05, .012, 'iron', n=13)
            for k in range(6):
                a = k * 1.047; s.blob((math.sin(a) * .38, y * .44, math.cos(a) * .38), (.035, .025, .035), 'iron', n=5, k=2)
        for k in range(5):
            s.ringtube((0, -.26 + .13 * k, 0), .33 + .02 * (k % 2), .075, 'cable', n=11, k=5, rot=(90, 0, 0))
    s.tube(bend([(.10, .165, .06), (.11, .07, .42), (.40, .05, .72), (.70, .05, .60)], 6), .045, 'cable', n=5)


@prop(S, 64, n=2)
def Scrap(s, i):
    """A heap of what was thrown away: 1.6 m across."""
    stuff(s)
    r = rnd(s, i)
    s.blob((0, 0, 0), (.72, .42, .56), 'rust', n=9, k=4, crease=18, shape=lambda p: np.array([p[0], max(p[1], 0) * (1 + .25 * math.sin(p[0] * 11 + i)), p[2]]))
    for k in range(7):
        a = k * 2.4 + i; q = .18 + .07 * k; s.box((math.cos(a) * q, .34 - .025 * k, math.sin(a) * q * .8), (.50, .035, .32), ('steel', 'brass', 'rust', 'iron')[k % 4], rot=tuple(r.uniform(-50, 50, 3) * [1, 3, 1]), bevel=.01)
    cog(s, (.34 - .5 * i, .46, .20), .28, .08, (-20, 40 * (-1) ** i, 14), 'brass' if i == 0 else 'steel', 8); s.tube(bend([(-.52, .06, .22), (-.30, .52, .20), (.0, .66, .10), (.30, .40, -.30)], 6), .055, 'rust' if i else 'brass', n=7)
    if i:
        s.lathe([(.16, 0), (.18, .3)], 'steel') if False else s.blob((.42, .28, .26), (.17, .20, .17), 'steel', n=8, k=4)
    s.ringtube((-.20 + .5 * i, .48, -.10), .26, .026, 'iron', n=11, k=4, rot=(50, 30, 0))


@prop(S, 128)
def Boiler(s):
    """An upright boiler with a face of sorts: a firebox grin, a gauge for an eye. 1.8 m across, 3.9 m to the top of its flue; front +Z."""
    stuff(s)
    s.paint('hull', 'metal', C(.60, .38, .26), rust=C(.42, .24, .16), rust_at=.5, rivets=(16, [.18, .5, .8]))
    s.lathe([(.80, .22), (.88, .28), (.88, 2.05), (.80, 2.30), (.58, 2.58), (.26, 2.74), (.20, 2.76)], 'hull', n=15)
    for y, r in ((.44, .89), (1.24, .89), (2.04, .89)):
        s.belt((0, y, 0), r, r, .12, .03, 'brass', n=15)
    for k in range(4):
        a = k * 1.571 + .785; s.tube([(math.sin(a) * .84, 0, math.cos(a) * .84), (math.sin(a) * .70, .34, math.cos(a) * .70)], [.12, .09], 'iron', n=6)
    s.slab([(-.36, -.14), (.36, -.14), (.36, .06), (.24, .20), (-.24, .20), (-.36, .06)], .16, 'iron', c=(0, .78, .84)); s.slab([(-.27, -.08), (.27, -.08), (.27, .04), (.18, .12), (-.18, .12), (-.27, .04)], .05, 'ember', c=(0, .78, .915))
    for k in range(5):
        s.box((-.20 + .10 * k, .80, .95), (.03, .24, .03), 'iron')
    dial(s, (.0, 1.66, .86), .22); valve(s, (.50, 1.44, .72), .15)
    s.tube(bend([(0, 2.70, -.10), (0, 3.10, -.14), (.10, 3.45, -.14), (.08, 3.80, -.14)], 5), [.19, .17, .17, .16, .16, .23], 'brass', n=9, cap1='dark'); s.tube(bend([(-.84, .90, .10), (-1.06, 1.10, .10), (-1.06, 2.10, .06), (-.62, 2.52, .0)], 7), .07, 'brass', n=7)


# ------------------------------------------------------------------ on the walls
@prop(S, 64, ground=None)
def JarShelf(s):
    """1.5 m of shelf on brackets: four glazed jars. The shelf's top is y 0."""
    stuff(s)
    s.box((0, -.03, .21), (1.54, .06, .42), 'woodx', bevel=.015)
    for x in (-.56, .56):
        s.tube(bend([(x, -.36, .03), (x, -.28, .16), (x, -.07, .34)], 3), .024, 'iron', n=4)
    for k, (h, r) in enumerate(((.34, .11), (.24, .13), (.42, .10), (.28, .12))):
        with s.at((-.54 + .36 * k, 0, .21)):
            s.lathe([(r * .6, 0), (r, h * .30), (r * 1.02, h * .55), (r * .55, h * .82), (r * .75, h), (r * .5, h * .98)], 'potg', n=9, cap1='dark')
            if k % 2:
                s.lathe([(r * .7, h), (r * .6, h * 1.08), (0, h * 1.14)], 'end', n=7)


@prop(S, 48, ground=None)
def Ristra(s):
    """A rope of red peppers from a peg (y 0): a metre long."""
    stuff(s)
    s.paint('pepper', 'plain', C(.86, .16, .08)); s.paint('husk', 'straw', C(.92, .82, .54))
    s.tube([(0, .0, 0), (0, .02, .15)], .025, 'wood', n=5); s.tube([(0, .02, .13), (0, -.12, .12)], .014, 'rope', n=3)
    for k in range(6):
        a = k * 1.047; s.spike((0, -.10, .12), (math.sin(a) * .12, .0, .12 + math.cos(a) * .07), .025, 'husk', n=4, steps=1)
    for k in range(21):
        a = k * 2.4; y = -.14 - .040 * k; w = .13 * math.sin(math.pi * min(1, (k + 3) / 20) ** .7) + .03; d = vec(math.sin(a), -.9, math.cos(a) * .7 + .15)
        p = vec(math.sin(a) * w * .4, y, .13 + math.cos(a) * w * .3); s.tube([p, p + d * .07, p + d * .15], [.028, .030, .002], 'pepper', n=4)


@prop(S, 48, ground=None)
def Gauge(s):
    """A pressure gauge on a stub of pipe up a wall: the dial at y 0, the pipe a metre down."""
    stuff(s)
    s.tube(bend([(0, -1.0, .08), (0, -.4, .08), (0, -.1, .08)], 3), .065, 'brass', n=7); s.belt((0, -.62, .08), .07, .07, .06, .02, 'iron', n=7); s.box((0, -.62, .02), (.26, .07, .05), 'iron', bevel=.01); dial(s, (0, 0, .10), .26)
    for x in (-1, 1):
        s.blob((x * .21, .17, .10), .035, 'iron', n=5, k=3)


@prop(S, 64, ground=None)
def PipeRun(s):
    """Pipes along a wall, 1.8 m of them at y 0, one dropping at +x to a metre below (the game sets it on the ground), a valve on the run."""
    stuff(s)
    s.tube([(-.95, 0, .15), (.70, 0, .15)], .095, 'brass', n=8); s.tube(bend([(.70, 0, .15), (.90, -.02, .15), (.92, -.24, .15)], 4), .095, 'brass', n=8); s.tube([(-.95, -.22, .11), (.40, -.22, .11), (.40, -.05, .13)], .045, 'rust', n=6)
    for x in (-.60, .30):
        s.belt((x, 0, .15), .10, .10, .09, .025, 'iron', n=8, tilt=(0, 0, 90)); s.box((x, 0, .04), (.10, .32, .06), 'iron', bevel=.012)
    s.ringtube((-.95, 0, .15), .10, .03, 'iron', n=9, k=4, rot=(0, 90, 0)); valve(s, (-.15, 0, .26), .17)


@prop(S, 32, ground=None)
def PipeDrop(s):
    """A metre of the same pipe down from y 0 (stretched by the game): a collar where it leaves the run, a strap half way, a boot at the foot."""
    stuff(s)
    s.rings([s.ring((0, y, .15), r, r, 8) for y, r in ((0, .125), (-.035, .125), (-.045, .095), (-.47, .092), (-.48, .115), (-.52, .115), (-.53, .092), (-.90, .095), (-.93, .135), (-.985, .155), (-1.0, .155))], ['brass', 'brass', 'brass', 'iron', 'iron', 'iron', 'brass', 'rust', 'rust', 'rust'], cap0=False, cap1=False, crease=40); s.box((0, -.50, .035), (.26, .05, .07), 'iron')


# ------------------------------------------------------------------ strung across the street (hung from y 0)
@prop(S, 32, ground=None)
def Cord(s):
    """A metre of cord along z, middle at the origin."""
    stuff(s)
    s.tube([(0, 0, -.5), (0, .012, 0), (0, 0, .5)], .022, 'rope', n=4)


@prop(S, 32, ground=None)
def BeadLantern(s):
    """A paper lantern on a loop."""
    stuff(s)
    s.tube([(0, .02, 0), (0, -.08, 0)], .008, 'dark', n=3); s.lathe([(.05, -.38), (.11, -.34), (.15, -.22), (.11, -.10), (.05, -.07)], 'globe', n=8, cap0='dark', cap1='dark'); s.ringtube((0, -.38, 0), .05, .016, 'dkwood', n=7, k=3, rot=(90, 0, 0)); s.ringtube((0, -.075, 0), .05, .016, 'dkwood', n=7, k=3, rot=(90, 0, 0)); s.spike((0, -.38, 0), (0, -.50, 0), .02, 'rope', n=4, steps=1)


@prop(S, 32, ground=None)
def BeadBulb(s):
    """A coloured bulb in a cap."""
    stuff(s)
    s.lathe([(.035, -.02), (.05, -.08), (.045, -.12)], 'iron', n=6); s.lathe([(0, -.32), (.05, -.29), (.085, -.21), (.05, -.12)], 'globe', n=7)


@prop(S, 32, n=2, ground=None)
def BeadFlag(s, i):
    """0 a swallow-tailed pennant, 1 a tattered one. Hangs flat across x, 0.34 wide, 0.4 deep."""
    stuff(s)
    out = [(-.17, 0), (.17, 0), (.15, -.40), (0, -.27), (-.15, -.40)] if i == 0 else [(-.17, 0), (.17, 0), (.16, -.34), (.09, -.26), (.04, -.46), (-.03, -.30), (-.09, -.42), (-.15, -.22)]
    s.slab(out, .02, 'paint', bulge=.0); s.box((0, -.035, 0), (.31, .035, .03), 'wax')


@prop('Green', 32, ground=None)
def BeadBloom(s):
    """A knot of blossom."""
    greens(s)
    for k in range(7):
        a = k * 2.4; d = vec(math.cos(a), -.3 - .15 * (k % 3), math.sin(a))
        card(s, [(-.02, 0), (.08, .09), (0, .16), (-.08, .09)], 'petal', at=(0, -.05, 0), rot=euler(0, math.degrees(math.atan2(d[0], d[2])), 0) @ euler(100 - 24 * (k % 3), 0, 0))
    s.blob((0, -.08, 0), .035, 'heart', n=5, k=3)
    for k in range(3):
        card(s, [(0, 0), (.05, .08), (0, .18), (-.05, .08)], 'tuft', at=(0, -.02, 0), rot=(70, 120 * k, 0))


# ------------------------------------------------------------------ at the water
@prop(S, 48)
def Mooring(s):
    """A pile with a rope thrown round it: 1.6 m from y 0 up, 0.4 across."""
    stuff(s)
    s.tube([(0, 0, 0), (.02, .8, 0), (0, 1.50, .01)], [.20, .18, .17], 'woody', n=9, cap1='end'); s.belt((0, 1.44, 0), .18, .18, .08, .015, 'iron', n=9)
    for k in range(3):
        s.ringtube((.01, 1.02 + .085 * k, 0), .20, .045, 'rope', n=10, k=5, rot=(90 + 4 * (k - 1), 0, 0))
    s.tube(bend([(.14, 1.06, .14), (.22, .70, .20), (.16, .20, .22)], 4), .035, 'rope', n=5)


@prop(S, 48, ground=None)
def Fender(s):
    """Hung from the quay's edge (y 0) 1.2 m down: a rope and a plaited fender."""
    stuff(s)
    s.tube([(0, .04, -.16), (0, .03, .0), (0, -.15, .06), (0, -.70, .06)], .022, 'rope', n=4); s.tube([(0, -.62, .10), (0, -.70, .12), (0, -.92, .14), (0, -1.12, .12), (0, -1.20, .10)], [.05, .15, .20, .15, .05], 'paint', n=8)
    for y in (-.78, -.92, -1.06):
        s.ringtube((0, y, .13), .17 if y != -.92 else .19, .022, 'rope', n=9, k=3, rot=(90, 0, 0))


@prop(S, 48, ground=None)
def Outfall(s):
    """A drain's mouth in a wall, facing +Z, 0.8 m across, dribbling something that glows."""
    stuff(s)
    with s.at((0, 0, 0), (90, 0, 0)):
        s.lathe([(.34, -.3), (.34, .40), (.42, .40), (.42, .52), (.34, .54), (.30, .50)], 'rust', n=12, cap1='dark')
    for x in (-.14, 0, .14):
        s.box((x, 0, .47), (.035, .60, .03), 'iron')
    s.tube(bend([(.02, -.24, .44), (.03, -.34, .60), (.02, -.70, .64), (.0, -1.2, .62)], 5), [.07, .085, .07, .06, .05, .03], 'glow', n=5)


# ------------------------------------------------------------------ what lines are tied up with (lay_hang.py)
@prop(S, 16, n=2, ground=None)
def Tie(s, i):
    """0 a metre of cord along z, from 0; 1 what it's tied to at the far end: a peg and a knot, its back at z 0."""
    stuff(s)
    if i == 0:
        s.tube([(0, 0, 0), (0, 0, 1)], .013, 'rope', n=4, cap0=False, cap1=False)
    else:
        s.tube([(0, 0, .02), (0, .010, -.070)], [.020, .015], 'end', n=6); s.ringtube((0, .004, -.026), .021, .010, 'rope', n=8, k=4); s.blob((.018, -.016, -.026), (.014, .014, .012), 'rope', n=5, k=4)
